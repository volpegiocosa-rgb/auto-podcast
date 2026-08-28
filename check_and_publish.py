#!/usr/bin/env python3
"""Controlla il feed RSS di Volpe Giocosa e genera i podcast per l'ultimo articolo nuovo."""

import json
import re
import subprocess
import sys
from pathlib import Path

import feedparser
import requests
from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parent
FEED_URL = "https://www.volpegiocosa.it/feed/"
STATE_FILE = BASE_DIR / "processed_articles.json"
PROMPT_FILE = BASE_DIR / "prompt_podcast.md"
OUTPUT_DIR = BASE_DIR / "output"
ENV_FILE = BASE_DIR / "BOT_Telegram.env"

AUDIO_KINDS = (
    ("riepilogo", "brief"),
    ("approfondimento", "deep-dive"),
)


def load_state() -> set[str]:
    if STATE_FILE.exists():
        return set(json.loads(STATE_FILE.read_text()))
    return set()


def save_state(processed: set[str]) -> None:
    STATE_FILE.write_text(json.dumps(sorted(processed), ensure_ascii=False, indent=2))


def get_new_entry(processed: set[str]):
    feed = feedparser.parse(FEED_URL)
    if not feed.entries:
        return None, None
    entry = feed.entries[0]
    guid = entry.get("id") or entry.link
    if guid not in processed:
        return entry, guid
    return None, None


def safe_filename(title: str) -> str:
    slug = re.sub(r"[^\w\- ]", "", title).strip().replace(" ", "_")
    return slug or "articolo"


def run_notebooklm(*args: str) -> str:
    result = subprocess.run(
        [str(BASE_DIR / ".venv" / "bin" / "notebooklm"), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def generate_audio(title: str, article_url: str) -> dict[str, Path]:
    run_notebooklm("create", title, "--use")
    run_notebooklm("source", "add", article_url)

    outputs: dict[str, Path] = {}
    slug = safe_filename(title)
    for kind, fmt in AUDIO_KINDS:
        run_notebooklm(
            "generate", "audio",
            "--prompt-file", str(PROMPT_FILE),
            "--format", fmt,
            "--language", "it",
            "--wait",
        )
        dest = OUTPUT_DIR / f"{slug}_{kind}.m4a"
        run_notebooklm("download", "audio", str(dest), "--latest", "--force")
        outputs[kind] = dest
    return outputs


def send_telegram_message(token: str, chat_id: str, text: str) -> None:
    resp = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": text},
        timeout=30,
    )
    resp.raise_for_status()


def send_telegram_audio(token: str, chat_id: str, path: Path, caption: str) -> None:
    with open(path, "rb") as audio:
        resp = requests.post(
            f"https://api.telegram.org/bot{token}/sendAudio",
            data={"chat_id": chat_id, "caption": caption},
            files={"audio": audio},
            timeout=180,
        )
    resp.raise_for_status()


def main() -> int:
    OUTPUT_DIR.mkdir(exist_ok=True)
    env = dotenv_values(ENV_FILE)
    token = env["TELEGRAM_BOT_TOKEN"]
    chat_id = env["TELEGRAM_CHAT_ID"]

    processed = load_state()
    entry, guid = get_new_entry(processed)
    if entry is None:
        return 0

    title = entry.title
    article_url = entry.link

    try:
        outputs = generate_audio(title, article_url)
    except subprocess.CalledProcessError as exc:
        send_telegram_message(
            token, chat_id,
            f"Errore nella generazione del podcast per '{title}':\n{exc.stderr}",
        )
        return 1

    processed.add(guid)
    save_state(processed)

    send_telegram_message(token, chat_id, f"Nuovo podcast generato per: {title}\n{article_url}")
    for kind, path in outputs.items():
        send_telegram_audio(token, chat_id, path, caption=f"{title} - {kind.capitalize()}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

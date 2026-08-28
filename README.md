# auto-podcast

Genera automaticamente un podcast (audio overview) a partire dall'ultimo articolo pubblicato su [Volpe Giocosa](https://www.volpegiocosa.it), usando [NotebookLM](https://notebooklm.google.com) di Google, e ne invia l'esito via Telegram.

## Come funziona

1. Controlla il feed RSS di Volpe Giocosa (`https://www.volpegiocosa.it/feed/`) alla ricerca di un nuovo articolo non ancora processato.
2. Se trovato, crea un nuovo notebook su NotebookLM con il titolo dell'articolo e vi aggiunge il link come fonte.
3. Genera due audio overview in italiano basati sul prompt in [`prompt_podcast.md`](prompt_podcast.md):
   - **Riepilogo** (formato *brief*)
   - **Approfondimento** (formato *deep-dive*)
4. Scarica entrambi gli audio nella cartella `output/`.
5. Invia un messaggio e i due file audio su Telegram tramite bot.

Lo script tiene traccia degli articoli già processati in `processed_articles.json`, così da elaborare solo quelli nuovi.

## Requisiti

- Python 3
- Un ambiente virtuale (`.venv`) con le dipendenze in `requirements.txt`
- [`notebooklm-py`](https://github.com/teng-lin/notebooklm-py) autenticato su un account Google con accesso a NotebookLM
- Un bot Telegram (token e chat ID)

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Autentica `notebooklm-py` (richiede un login via browser una tantum — vedi la documentazione del progetto per il flusso headless basato su master token):

```bash
.venv/bin/notebooklm login --account tuo-account@gmail.com
```

Copia `BOT_Telegram.env.example` in `BOT_Telegram.env` e inserisci le tue credenziali del bot Telegram:

```bash
cp BOT_Telegram.env.example BOT_Telegram.env
```

## Uso

```bash
.venv/bin/python check_and_publish.py
```

Lo script non produce output se non c'è un nuovo articolo o in caso di errore (in tal caso invia i dettagli via Telegram).

## Automazione

Per eseguirlo automaticamente ogni giorno, aggiungi una riga a crontab (`crontab -e`):

```
1 1 * * * cd /percorso/a/auto-podcast && /percorso/a/auto-podcast/.venv/bin/python check_and_publish.py >> logs/cron.log 2>&1
```

## Struttura del progetto

| File / cartella | Contenuto |
|---|---|
| `check_and_publish.py` | Script principale |
| `prompt_podcast.md` | Prompt usato per generare gli script dei podcast |
| `BOT_Telegram.env` | Credenziali del bot Telegram (non versionato) |
| `processed_articles.json` | Stato degli articoli già processati (non versionato) |
| `output/` | Audio generati (non versionato) |
| `logs/` | Log di esecuzione (non versionato) |

## Licenza

GPLv3, vedi [LICENSE](LICENSE).

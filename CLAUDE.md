# File per la creazione automatica di podcast

## Obiettivo
Scaricare l'ultimo articolo non ancora processato da https://www.volpegiocosa.it e crearne un podcast

## Processo
1. Verifica se è uscito un nuovo articolo su Volpe Giocosa via RSS
2. Se sì, allora cre aun notebook con il nome del titolo dell'articolo
3. Invia il link a Notebook LLM di google con all'account matteo.volpi gmail.com ( *fonte* )
4. Usa il prompt in *prompt_podcast.md* per generare un **overview audio** di *Riepilogo*
5. Ripeti il passo 4 generando una **overview audio** di *Approfondimemto*
6. Invia via Telegram esito (API token in *BOT_Telegram.env*)

## Scelta di package per notebook LLM da CLI
Esistono package come notebooklm-py su github
Questa è la prima scelta.
Se fallisce cerca tu e condividi la scelta

## Macchina target
Mini server Debian

## Guardrail
1. usa python
2. se sono necessari package python da installare, crea un ambiente virtuale ( *.venv*)
3. usa solo librerie open-source
4. gli output audio generati devono essere salvati nella cartella *output*

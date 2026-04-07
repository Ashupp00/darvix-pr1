# The Empathy Engine

An emotion-aware Text-to-Speech (TTS) service that detects the emotion of input text and **modulates the voice** (rate, pitch, volume) to produce more human-like audio output.

This repo includes:
- A **CLI** for quick testing
- A simple **FastAPI web UI** with an embedded audio player
- **SSML-based** modulation for expressive control

## Core idea

1. Detect emotion from text (at least **Happy / Frustrated / Neutral**)
2. Map emotion + intensity to **voice parameters** (rate, pitch, volume)
3. Generate a playable **audio file** (MP3)

## Tech choices

- **Emotion detection**: VADER sentiment (`vaderSentiment`)  
  - Lightweight, no GPU required, good for quick demos
  - Produces a continuous sentiment score we use for **intensity scaling**
- **TTS**: Microsoft Edge neural voices via `edge-tts`  
  - Uses SSML-like prosody controls: **rate**, **pitch**, **volume**
  - Outputs MP3 files directly

> Note: `edge-tts` requires an internet connection because it uses Microsoft’s online voices.

---

## Setup (Windows / PowerShell)

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Run (CLI)

Generate an MP3 from text:

```bash
python -m empathy_engine.cli --text "This is the best news ever!"
```

You’ll see:
- detected emotion + intensity
- path to the generated audio file (saved under `outputs/`)

More options:

```bash
python -m empathy_engine.cli --help
```

---

## Run (Web Demo)

Start the server:

```bash
uvicorn empathy_engine.web:app --reload
```

Open in your browser:
- `http://127.0.0.1:8000`

Type text, click **Generate**, and play the audio in-page.

---

## Emotion → Voice mapping

We classify into 3 categories using VADER’s compound score:

- **Happy/Positive**: compound >= +0.25
- **Frustrated/Negative**: compound <= -0.25
- **Neutral**: otherwise

Then we scale modulation intensity based on \(|compound|\) (clamped to \([0, 1]\)):

- Happy → faster rate, higher pitch, slightly louder
- Frustrated → slower rate, lower pitch, slightly quieter
- Neutral → baseline settings

All modulation is implemented via SSML prosody parameters passed to `edge-tts`.

---

## Project layout

```
empathy_engine/
  __init__.py
  emotion.py        # emotion detection + intensity
  voice.py          # mapping emotion -> rate/pitch/volume + SSML builder
  tts.py            # edge-tts wrapper that writes MP3
  cli.py            # CLI entrypoint
  web.py            # FastAPI app + HTML UI
outputs/            # generated audio files (gitignored)
```

---

## Example prompts to try

- Happy: `"That’s fantastic — thank you so much!"`
- Frustrated: `"This is incredibly frustrating. Nothing works and I’m tired of repeating myself."`
- Neutral: `"Your order has been processed. Delivery is scheduled for tomorrow."`


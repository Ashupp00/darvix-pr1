from __future__ import annotations

import base64
from pathlib import Path

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

from .emotion import detect_emotion
from .tts import synthesize_to_mp3
from .voice import map_emotion_to_params


app = FastAPI(title="The Empathy Engine")
OUTPUT_DIR = Path("outputs")


def _mp3_to_data_url(path: Path) -> str:
    data = path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:audio/mpeg;base64,{b64}"


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>The Empathy Engine</title>
    <style>
      body { font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial; padding: 24px; max-width: 900px; margin: 0 auto; background: #1e3a8a; color: #ffffff; }
      textarea { width: 100%; min-height: 140px; padding: 12px; font-size: 16px; }
      button { padding: 10px 14px; font-size: 16px; cursor: pointer; }
      .card { border: 1px solid #93c5fd; border-radius: 12px; padding: 16px; margin-top: 16px; background: rgba(255, 255, 255, 0.08); }
      .meta { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; }
      code { background: rgba(255, 255, 255, 0.2); padding: 2px 6px; border-radius: 6px; color: #ffffff; }
    </style>
  </head>
  <body>
    <h2>The Empathy Engine</h2>
    <p>Type text, generate speech, and hear the emotion-aware modulation (rate, pitch, volume).</p>
    <form method="post" action="/synthesize">
      <textarea name="text" placeholder="Try: This is the best news ever!"></textarea>
      <div style="margin-top: 12px;">
        <button type="submit">Generate</button>
      </div>
    </form>
  </body>
</html>
"""


@app.post("/synthesize", response_class=HTMLResponse)
def synthesize(text: str = Form(...)) -> str:
    emotion_result = detect_emotion(text)
    params = map_emotion_to_params(emotion_result.emotion, emotion_result.intensity)
    tts_result = synthesize_to_mp3(text=text, params=params, out_dir=OUTPUT_DIR)
    audio_url = _mp3_to_data_url(tts_result.path)

    return f"""
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>The Empathy Engine</title>
    <style>
      body {{ font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial; padding: 24px; max-width: 900px; margin: 0 auto; background: #1e3a8a; color: #ffffff; }}
      textarea {{ width: 100%; min-height: 140px; padding: 12px; font-size: 16px; }}
      button {{ padding: 10px 14px; font-size: 16px; cursor: pointer; }}
      .card {{ border: 1px solid #93c5fd; border-radius: 12px; padding: 16px; margin-top: 16px; background: rgba(255, 255, 255, 0.08); }}
      .meta {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; }}
      code {{ background: rgba(255, 255, 255, 0.2); padding: 2px 6px; border-radius: 6px; color: #ffffff; }}
    </style>
  </head>
  <body>
    <h2>The Empathy Engine</h2>
    <form method="post" action="/synthesize">
      <textarea name="text">{text}</textarea>
      <div style="margin-top: 12px;">
        <button type="submit">Generate</button>
        <a href="/" style="margin-left: 12px;">Reset</a>
      </div>
    </form>

    <div class="card">
      <div class="meta">
        <div><b>Emotion</b>: <code>{emotion_result.emotion.value}</code></div>
        <div><b>Compound</b>: <code>{emotion_result.compound:.3f}</code></div>
        <div><b>Intensity</b>: <code>{emotion_result.intensity:.3f}</code></div>
        <div><b>Voice</b>: <code>{tts_result.voice}</code></div>
        <div><b>Rate</b>: <code>{tts_result.params.rate}</code></div>
        <div><b>Pitch</b>: <code>{tts_result.params.pitch}</code></div>
        <div><b>Volume</b>: <code>{tts_result.params.volume}</code></div>
        <div><b>File</b>: <code>{tts_result.path.as_posix()}</code></div>
      </div>
      <div style="margin-top: 12px;">
        <audio controls src="{audio_url}"></audio>
      </div>
    </div>
  </body>
</html>
"""


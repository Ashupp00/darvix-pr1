from __future__ import annotations

import asyncio
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

import edge_tts

from .voice import VoiceParams


@dataclass(frozen=True)
class TTSResult:
    path: Path
    voice: str
    params: VoiceParams


DEFAULT_VOICE = os.environ.get("EMPATHY_ENGINE_VOICE", "en-US-JennyNeural")


async def synthesize_to_mp3_async(
    *,
    text: str,
    params: VoiceParams,
    out_dir: Path,
    voice: str = DEFAULT_VOICE,
    filename: str | None = None,
) -> TTSResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    name = filename or f"{uuid.uuid4().hex}.mp3"
    out_path = out_dir / name

    # Pass raw input text so the output always speaks exactly what was provided.
    communicator = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=params.rate,
        pitch=params.pitch,
        volume=params.volume,
    )
    await communicator.save(str(out_path))
    return TTSResult(path=out_path, voice=voice, params=params)


def synthesize_to_mp3(
    *,
    text: str,
    params: VoiceParams,
    out_dir: Path,
    voice: str = DEFAULT_VOICE,
    filename: str | None = None,
) -> TTSResult:
    return asyncio.run(
        synthesize_to_mp3_async(
            text=text, params=params, out_dir=out_dir, voice=voice, filename=filename
        )
    )


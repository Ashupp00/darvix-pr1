from __future__ import annotations

import argparse
from pathlib import Path

from .emotion import detect_emotion
from .tts import synthesize_to_mp3
from .voice import map_emotion_to_params


def main() -> int:
    parser = argparse.ArgumentParser(prog="empathy-engine")
    parser.add_argument("--text", type=str, required=True, help="Input text to synthesize.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory to write audio files.",
    )
    parser.add_argument(
        "--voice",
        type=str,
        default=None,
        help="Optional Edge TTS voice (e.g. en-US-JennyNeural).",
    )
    args = parser.parse_args()

    emotion_result = detect_emotion(args.text)
    params = map_emotion_to_params(emotion_result.emotion, emotion_result.intensity)

    tts_result = synthesize_to_mp3(
        text=args.text,
        params=params,
        out_dir=args.out_dir,
        voice=args.voice or "en-US-JennyNeural",
    )

    print(f"emotion={emotion_result.emotion.value} compound={emotion_result.compound:.3f}")
    print(f"intensity={emotion_result.intensity:.3f}")
    print(f"rate={tts_result.params.rate} pitch={tts_result.params.pitch} volume={tts_result.params.volume}")
    print(f"voice={tts_result.voice}")
    print(f"audio_file={tts_result.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


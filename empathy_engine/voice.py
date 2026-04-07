from __future__ import annotations

from dataclasses import dataclass

from .emotion import Emotion


@dataclass(frozen=True)
class VoiceParams:
    """
    Prosody parameters for edge-tts SSML.

    edge-tts expects:
    - rate: string like "+10%" or "-15%"
    - pitch: string like "+6Hz" or "-4Hz"
    - volume: string like "+0%" or "-5%" (or "default")
    """

    rate: str
    pitch: str
    volume: str


def _pct(value: float) -> str:
    sign = "+" if value >= 0 else "-"
    return f"{sign}{abs(int(round(value)))}%"


def _hz(value: float) -> str:
    sign = "+" if value >= 0 else "-"
    return f"{sign}{abs(int(round(value)))}Hz"


def map_emotion_to_params(emotion: Emotion, intensity: float) -> VoiceParams:
    """
    Map an emotion + intensity (0..1) to prosody parameters.
    Intensity scaling makes small sentiment changes subtle and strong sentiment changes obvious.
    """
    intensity = min(1.0, max(0.0, float(intensity)))

    # Baseline
    base_rate = 0.0
    base_pitch_hz = 0.0
    base_volume = 0.0

    if emotion == Emotion.HAPPY:
        # Faster, brighter, slightly louder
        rate = base_rate + (5 + 10 * intensity)  # +5% .. +15%
        pitch = base_pitch_hz + (1 + 5 * intensity)  # +1Hz .. +6Hz
        volume = base_volume + (1 + 4 * intensity)  # +1% .. +5%
    elif emotion == Emotion.FRUSTRATED:
        # Slower, lower, slightly quieter
        rate = base_rate - (5 + 10 * intensity)  # -5% .. -15%
        pitch = base_pitch_hz - (1 + 5 * intensity)  # -1Hz .. -6Hz
        volume = base_volume - (1 + 4 * intensity)  # -1% .. -5%
    else:
        # Neutral: keep near default, but add tiny smoothing with intensity (mostly 0)
        rate = base_rate
        pitch = base_pitch_hz
        volume = base_volume

    return VoiceParams(rate=_pct(rate), pitch=_hz(pitch), volume=_pct(volume))


def build_ssml(text: str, params: VoiceParams) -> str:
    # edge-tts supports SSML <speak><prosody ...>text</prosody></speak>
    safe_text = (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        "<speak version='1.0' xml:lang='en-US'>"
        f"<prosody rate='{params.rate}' pitch='{params.pitch}' volume='{params.volume}'>"
        f"{safe_text}"
        "</prosody></speak>"
    )


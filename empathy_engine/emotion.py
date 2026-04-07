from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class Emotion(str, Enum):
    HAPPY = "happy"
    FRUSTRATED = "frustrated"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class EmotionResult:
    emotion: Emotion
    compound: float
    intensity: float  # 0..1


_analyzer = SentimentIntensityAnalyzer()


def detect_emotion(text: str) -> EmotionResult:
    """
    Detect emotion using VADER.

    - compound is in [-1, 1]
    - intensity is abs(compound) normalized to [0, 1]
    """
    scores = _analyzer.polarity_scores(text or "")
    compound = float(scores.get("compound", 0.0))

    if compound >= 0.25:
        emotion = Emotion.HAPPY
    elif compound <= -0.25:
        emotion = Emotion.FRUSTRATED
    else:
        emotion = Emotion.NEUTRAL

    intensity = min(1.0, max(0.0, abs(compound)))
    return EmotionResult(emotion=emotion, compound=compound, intensity=intensity)


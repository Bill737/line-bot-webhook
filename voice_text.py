"""Prepare LINE replies for clear voice delivery."""

import re


VOICE_DIRECTION = "[clear Mandarin pronunciation, articulate every word, moderate pace, gentle sentence pauses]"
MAX_VOICE_TEXT_CHARS = 1800


def normalize_voice_text(text: str) -> str:
    spoken = text.strip()
    spoken = re.split(r"\n\s*參考(?:來源|資料)\s*[：:]", spoken, maxsplit=1)[0]
    spoken = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", spoken)
    spoken = re.sub(r"https?://\S+|www\.\S+", "", spoken)
    spoken = re.sub(r"^\s*[-*•]\s*", "", spoken, flags=re.MULTILINE)
    spoken = re.sub(r"\s+", " ", spoken).strip()
    if not spoken:
        return ""
    if len(spoken) > MAX_VOICE_TEXT_CHARS:
        clipped = spoken[:MAX_VOICE_TEXT_CHARS]
        boundary = max(clipped.rfind(mark) for mark in "。！？!?；;，,")
        if boundary >= MAX_VOICE_TEXT_CHARS // 2:
            clipped = clipped[: boundary + 1]
        spoken = clipped.rstrip("，,；;") + "。"
    # Let the TTS model infer pauses from real punctuation. Inline pause tags
    # can be spoken as artifacts or cause an audible throat catch between clips.
    spoken = re.sub(r"\s+", " ", spoken).strip()
    return spoken


def prepare_voice_text(text: str) -> str:
    spoken = normalize_voice_text(text)
    return f"{VOICE_DIRECTION} {spoken}" if spoken else ""

"""Central configuration. Reads from environment (.env) with safe defaults."""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # dotenv is optional at runtime
    pass


@dataclass(frozen=True)
class Config:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o")
    transcribe_model: str = os.getenv("OPENAI_TRANSCRIBE_MODEL", "whisper-1")
    stockout_threshold: int = int(os.getenv("STOCKOUT_MENTION_THRESHOLD", "2"))


CONFIG = Config()

# Extensions we treat as already-transcribed text vs. media that needs transcription.
TEXT_EXTENSIONS = {".txt", ".md", ".vtt", ".srt"}
MEDIA_EXTENSIONS = {".mp3", ".mp4", ".m4a", ".wav", ".mov", ".mpga", ".webm", ".mpeg"}

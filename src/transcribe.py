"""Ingestion + transcription step.

Accepts either an already-transcribed text file (.txt/.vtt/.srt) or a media
file (.mp3/.mp4/...). Media is sent to OpenAI's transcription API.
"""
from __future__ import annotations

import logging
import os

from config import CONFIG, MEDIA_EXTENSIONS, TEXT_EXTENSIONS

log = logging.getLogger("transcribe")


def transcribe(input_path: str) -> str:
    """Return the meeting transcript as plain text.

    Text inputs are read directly; media inputs are transcribed via the API.
    """
    ext = os.path.splitext(input_path)[1].lower()

    if ext in TEXT_EXTENSIONS:
        log.info("Input is text (%s); skipping transcription.", ext)
        with open(input_path, "r", encoding="utf-8") as fh:
            return fh.read()

    if ext in MEDIA_EXTENSIONS:
        log.info("Input is media (%s); transcribing via %s.", ext, CONFIG.transcribe_model)
        return _transcribe_media(input_path)

    raise ValueError(f"Unsupported input type: {ext}")


def _transcribe_media(input_path: str) -> str:
    if not CONFIG.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is required to transcribe media. "
            "Set it in .env or pass an already-transcribed .txt file."
        )
    from openai import OpenAI

    client = OpenAI(api_key=CONFIG.openai_api_key)
    with open(input_path, "rb") as media:
        result = client.audio.transcriptions.create(
            model=CONFIG.transcribe_model,
            file=media,
        )
    return result.text

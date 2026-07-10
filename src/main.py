"""End-to-end orchestrator for the meeting-to-deck POC.

Flow:  ingest -> transcribe -> summarize (AI + rules) -> render deck -> hand off
Each step logs, and the structured summary is persisted alongside the deck so the
output is auditable (transcript -> JSON -> slides all traceable).

Usage:
    python src/main.py --input sample_data/synthetic_retail_ai_transcript.txt --mock
    python src/main.py --input path/to/meeting.mp4            # real transcription + LLM
"""
from __future__ import annotations

import argparse
import json
import logging
import os
from datetime import datetime

from transcribe import transcribe
from summarize import summarize
from deck import build_pptx

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(name)-10s  %(message)s")
log = logging.getLogger("main")


def run(input_path: str, out_dir: str, mock: bool) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    log.info("STEP 1/4  Ingest + transcribe: %s", input_path)
    transcript = transcribe(input_path)
    transcript_path = os.path.join(out_dir, f"transcript_{stamp}.txt")
    with open(transcript_path, "w", encoding="utf-8") as fh:
        fh.write(transcript)
    log.info("          %d chars of transcript saved -> %s", len(transcript), transcript_path)

    log.info("STEP 2/4  Summarize (AI + business rules)%s", " [MOCK]" if mock else "")
    summary = summarize(transcript, mock=mock)
    summary_path = os.path.join(out_dir, f"summary_{stamp}.json")
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    log.info("          Structured summary saved -> %s", summary_path)

    log.info("STEP 3/4  Render slide deck")
    deck_path = os.path.join(out_dir, f"deck_{stamp}.pptx")
    build_pptx(summary, deck_path)

    log.info("STEP 4/4  HUMAN REVIEW CHECKPOINT")
    log.info("          Review %s, then approve before distribution (Slack/email).", deck_path)
    log.info("          [Production] on approval: upload to Drive + notify leadership channel.")

    return {"transcript": transcript_path, "summary": summary_path, "deck": deck_path}


def main() -> None:
    ap = argparse.ArgumentParser(description="Meeting recording/transcript -> slide deck")
    ap.add_argument("--input", required=True, help="Path to transcript (.txt) or media (.mp4/.mp3/...)")
    ap.add_argument("--out", default="output", help="Output directory (default: output)")
    ap.add_argument("--mock", action="store_true",
                    help="Skip the LLM call and use a canned summary (runs with no API key)")
    args = ap.parse_args()

    paths = run(args.input, args.out, args.mock)
    print("\nDone. Artifacts:")
    for k, v in paths.items():
        print(f"  {k:10s} {v}")


if __name__ == "__main__":
    main()

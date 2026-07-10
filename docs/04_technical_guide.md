# Part 4b — Technical Guide (team)

## Structure
```
meeting-deck-automation/
├── src/
│   ├── config.py       # env + defaults (models, thresholds)
│   ├── transcribe.py   # ingest: text passthrough OR media -> Whisper
│   ├── summarize.py    # GPT-4o JSON-mode + deterministic business rules
│   ├── deck.py         # structured JSON -> .pptx (Google Slides path documented)
│   └── main.py         # orchestrator: ingest -> transcribe -> summarize -> deck
├── sample_data/        # synthetic_retail_ai_transcript.txt
├── output/sample/      # committed example run (transcript, summary JSON, deck)
├── docs/               # architecture, cost, client + team guides
├── requirements.txt
└── .env.example
```

Pipeline: `main.run()` calls `transcribe()` → `summarize()` → `build_pptx()` and
persists all three artifacts with a shared timestamp for traceability.

## Environment setup
```bash
python -m venv .venv
# Windows:  .\.venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in OPENAI_API_KEY
```

Run:
```bash
# Offline demo (no API key, canned summary) — proves the deck pipeline:
python src/main.py --input sample_data/synthetic_retail_ai_transcript.txt --mock

# Real run on a transcript (LLM call):
python src/main.py --input path/to/transcript.txt

# Real run on media (transcribe + LLM):
python src/main.py --input path/to/meeting.mp4
```

## Where API keys live
- **Local/dev:** `.env` (gitignored). Never commit it. `.env.example` documents keys.
- **Production:** a secrets manager (Google Secret Manager / n8n credentials store),
  injected as env vars at runtime. No keys in code, logs, or the repo.
- Only `OPENAI_API_KEY` is required for the POC. Google Slides/Drive/Slack in
  production use a **service account** JSON (Slides + Drive + Gmail scopes) stored the
  same way.

## Configuration knobs (`config.py` / env)
- `OPENAI_CHAT_MODEL` (default `gpt-4o`), `OPENAI_TRANSCRIBE_MODEL` (default `whisper-1`).
- `STOCKOUT_MENTION_THRESHOLD` — business-rule sensitivity for the merchandising flag.

## Troubleshooting
| Symptom | Likely cause | Fix |
|---|---|---|
| `OPENAI_API_KEY is required...` | no key set | add to `.env`, or use `--mock` |
| `Unsupported input type` | odd file extension | convert to a supported text/media type (see `config.py`) |
| Summary missing keys / wrong count | model drifted from schema | `_validate()` warns; re-run (temp is 0.2), tighten prompt, or fall back to `--mock` |
| Empty/garbled transcript | poor audio quality | check source recording; consider Deepgram w/ diarization |
| Deck text overflows a slide | very long summary | text boxes wrap; split long bullets or shorten prompt output |

## Known points of failure / friction to monitor (if extended)
- **Input consistency/adoption** — the biggest risk per the client; managers may not
  upload on time or use agreed formats. Monitor inbox arrival rate; nudge via Slack.
- **Transcript quality** — drives everything downstream; watch transcription confidence.
- **Duplicated/merged action items** — dedupe pass recommended before deck render.
- **Schema drift / hallucination** — JSON mode + validation + rules mitigate; log any
  validation warnings and sample outputs for human spot-checks.
- **Cost creep** — long meetings inflate tokens; enforce chunking + retention policy.

## Logging & monitoring (recommended)
- **App logs:** structured logs already emitted per step (`main`, `transcribe`,
  `summarize`, `deck`). Ship to a log service (Better Stack / Cloud Logging).
- **Run ledger:** append each run (timestamp, input, artifact paths, token cost,
  validation warnings) to a Sheet/Postgres table — doubles as the audit trail.
- **Alerts:** notify on pipeline failure, empty transcript, or validation warnings.
- **Quality metric:** track human edit-rate on decks as a proxy for output quality.

## Production adapter (Google Slides)
`deck.build_pptx()` and the documented Slides path share the same `summary` dict.
To go live: swap `.pptx` for Slides `presentations.batchUpdate`, upload/share via
Drive API, and post the link to Slack — see `deck.google_slides_instructions()` and
`docs/01_architecture.md`.

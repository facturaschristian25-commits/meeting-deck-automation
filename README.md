# Meeting → Deck Automation

Turn a video-meeting **recording + transcript** into a leadership-ready, **editable
slide deck** (executive summary, 3 objectives, 3 action items, next steps) — with a
human-approval gate before anything is shared.

Built as a scoped POC for the FulcrumLATAM / Main Street AI Advisors **AI Engineer**
take-home, using the BrightLane Retail discovery-call transcript.

## Submission contents
| Part | Deliverable | Location |
|---|---|---|
| 1 | Solution architecture (+ diagram) | [`docs/01_architecture.md`](docs/01_architecture.md) |
| 2 | Technology cost estimate | [`docs/02_cost_estimate.md`](docs/02_cost_estimate.md) |
| 3 | Functional build (POC) | [`src/`](src/) + sample run in [`output/sample/`](output/sample/) |
| 4 | Docs — client (non-technical) | [`docs/03_client_guide.md`](docs/03_client_guide.md) |
| 4 | Docs — team (technical) | [`docs/04_technical_guide.md`](docs/04_technical_guide.md) |
| — | POC video (~2–3 min) | [Loom walkthrough](https://www.loom.com/share/225b8d90cfd24dc8a6d484492d54f935) |
| — | Video walkthrough script | [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md) |

## Quick start
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate   |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Offline demo — no API key needed, uses a canned summary to prove the deck pipeline:
python src/main.py --input sample_data/synthetic_retail_ai_transcript.txt --mock

# Real run (needs OPENAI_API_KEY in .env): transcript or media in, deck out
python src/main.py --input sample_data/synthetic_retail_ai_transcript.txt
python src/main.py --input path/to/meeting.mp4
```
Outputs (transcript, structured JSON, `.pptx`) land in `output/`. A committed example
is in [`output/sample/`](output/sample/).

## Pipeline
`ingest → transcribe (Whisper) → summarize (GPT-4o + business rules) → render deck → human review → deliver`

- **Auditable:** every run saves transcript → JSON → deck, all linked; risk flags carry evidence.
- **Grounded:** GPT-4o in JSON mode + deterministic rules (client asked for "AI + rules, not AI intuition").
- **Deck:** POC renders `.pptx` (zero cloud auth) via `python-pptx`; **Google Slides**
  is the documented production path (client lives in Google Workspace).

## Scope, assumptions & what I'd do next
- **Phase one only:** internal meeting intelligence. Customer-support triage is a
  documented phase two (higher risk, deferred).
- **Assumptions:** ~20 meetings/month, ~45 min avg; messy inputs expected; `.pptx` used
  for demoability with Slides as prod path. Full list in the docs.
- **Points of failure I'd monitor if extended:** input/upload consistency, transcript
  quality, duplicated action items, schema drift/hallucination, token-cost creep on
  long meetings. See [`docs/04_technical_guide.md`](docs/04_technical_guide.md).
- **Stopped at a clean point** per the 2-hour guidance: working end-to-end pipeline +
  full docs + cost sheet; Google Slides adapter and real orchestrator wiring are
  documented but not fully implemented.

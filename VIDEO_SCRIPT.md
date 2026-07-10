# 2–3 min Screen-Share Script

Goal: show the flow, where a human reviews, and how errors surface — not styling.

## 0:00 — Framing (20s)
- "This turns a meeting recording/transcript into a leadership deck: exec summary,
  3 objectives, 3 action items, next steps. Built for the BrightLane discovery call."
- Show `README.md` submission table (the 4 parts).

## 0:20 — Architecture (30s)
- Open `docs/01_architecture.md`, show the Mermaid diagram.
- Trace it: Drive inbox webhook → transcribe → GPT-4o + rules → Slides → **human
  approval** → Slack/email. Call out auditability (transcript → JSON → deck) and the
  two options (low-code n8n vs custom).

## 0:50 — Run the POC (50s)
- Terminal: `python src/main.py --input sample_data/synthetic_retail_ai_transcript.txt --mock`
- Narrate the 4 logged steps as they print. Point out **STEP 4 human-review checkpoint**.
- Show the artifacts written to `output/` (transcript, `summary_*.json`, `deck_*.pptx`).

## 1:40 — Show the outputs (40s)
- Open `output/sample/summary_brightlane_sample.json`: highlight grounded action items
  (owner/due), and `risks_flags` with **evidence + confidence** = "shows its work".
- Open `deck_brightlane_sample.pptx`: 6 editable slides; note the "human review
  required before distribution" footer.

## 2:20 — Cost + how errors surface (30s)
- `docs/02_cost_estimate.md`: ~$31–$96/mo at 20 meetings, well under $1,500 budget;
  transcription minutes are the main variable driver.
- How errors surface: JSON schema `_validate()` warnings, business-rule flags, and the
  mandatory human gate. Mention Whisper for real audio (`--mock` off).

## 2:50 — Close (10s)
- "Stopped at a clean point: working pipeline + full docs. Next: wire the Google Slides
  adapter and the real orchestrator/webhook." Point to Scope section in README.

---
### Recording tips
- Record with the OS screen recorder or Loom; keep terminal font large.
- Do a dry `--mock` run first so it's instant on camera.
- Keep the committed `output/sample/` open in tabs to avoid fumbling.

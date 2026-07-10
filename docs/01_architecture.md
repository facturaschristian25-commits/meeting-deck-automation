# Part 1 — Solution Architecture

**Use case:** After a video meeting ends, automatically produce a leadership-ready
Google Slides deck (executive summary, 3 objectives, 3 action items, next steps)
from the recording + transcript, with human approval before anything is shared.

**Design principles (from the discovery call):** practical over sophisticated,
cost-controlled (< $1,500/mo phase one), explainable/auditable ("show its work"),
maintainable by a non-engineer, and human-in-the-loop for anything distributed.

---

## 1. End-to-end dataflow

```mermaid
flowchart TD
    A["Meeting ends<br/>(Google Meet / Zoom)"] -->|recording saved| B["Google Drive intake folder<br/>/inbox"]
    B -->|Drive 'file created' webhook| C["Orchestrator<br/>(n8n / Cloud Function)"]
    C --> D["1. Ingest<br/>fetch media + optional notes"]
    D --> E["2. Transcribe<br/>Whisper / Deepgram"]
    E --> F["3. AI inference<br/>GPT-4o -> structured JSON"]
    F --> G["3b. Business rules<br/>deterministic flags"]
    G --> H["4. Format<br/>Google Slides API + email draft"]
    H --> I["5. Store<br/>transcript + JSON + deck<br/>(auditable trail)"]
    I --> J{"6. Human review<br/>Sarah / Marcus approve"}
    J -->|approved| K["Deliver<br/>Slack notify + email + shared deck link"]
    J -->|edits| H
```

Text form of the pipeline: **Ingestion → Transcription → AI inference (+ rules) →
Formatting → Storage → Human review → Delivery.**

---

## 2. Components, integration points, triggers

| Stage | What happens | Integration point | Trigger |
|---|---|---|---|
| **Ingestion** | User (or Meet/Zoom auto-recording) drops the recording + optional notes into a Drive `/inbox` folder | Google Drive API | **Drive push notification (webhook)** on new file — event-driven, no polling |
| **Transcription** | Media → text with timestamps/speakers | OpenAI Whisper API (POC) or Deepgram (scale) | Called by orchestrator |
| **AI inference** | Transcript → structured JSON (summary, 3 objectives, 3 actions, next steps, risk flags w/ evidence) | OpenAI GPT-4o, JSON mode, temp 0.2 | Called by orchestrator |
| **Business rules** | Deterministic checks layered on the model (e.g. stock-out mentions ≥ threshold → merchandising flag) | Local code | In-process |
| **Formatting** | JSON → Google Slides deck (5–6 slides) + email draft | Google Slides API + Gmail API | Called by orchestrator |
| **Storage** | Persist transcript, JSON, and deck link for traceability | Google Drive + a lightweight table (Sheet / Postgres) | In-process |
| **Human review** | Approver opens editable deck, edits, clicks approve | Slack interactive message / Drive comment | Manual gate (mandatory) |
| **Delivery** | Post "summary package ready" + deck link to leadership channel; send email | Slack API + Gmail API | On approval |

**Scheduler:** primarily event-driven (Drive webhook). A nightly cron sweep is a
fallback to catch any file the webhook missed (idempotent via processed-file ID list).

---

## 3. Technology choices & justification

| Concern | Choice | Why (cost / flexibility / maintainability) |
|---|---|---|
| **Language** | Python | Best-in-class SDKs for OpenAI, Google APIs, `python-pptx`; easy for one ops analyst to read/maintain. |
| **Orchestration** | **n8n** (self-host or cloud) for phase one; plain Python script/Cloud Function as the "lightweight custom" alternative | Client asked for "practical over ideological": low-code n8n is visual and maintainable by a non-engineer; a Python Cloud Function is cheaper and more portable if they prefer custom. Both were presented as the two options Sarah requested. |
| **Transcription** | Whisper API (POC) → Deepgram Nova (scale) | Whisper is simplest to start; Deepgram is cheaper/faster per minute at volume with diarization. Swappable behind one function. |
| **LLM** | GPT-4o, JSON mode | Strong summarization + structured output; JSON mode makes downstream deck generation deterministic. Provider-swappable (Claude) via one module. |
| **Grounding** | GPT-4o **+ deterministic business rules** | Directly answers Sarah's "AI + rules, not AI intuition" requirement; every flag carries traceable evidence. |
| **Deck output** | Google Slides API (prod) / `python-pptx` (POC) | Client already lives in Google Workspace and wants *editable* decks. `python-pptx` lets the POC run with zero cloud auth; the same JSON maps onto Slides `batchUpdate`. |
| **Intake/Output UX** | Google Drive shared folder | Simplest UX for a non-technical team already on Workspace; outputs "land where they work." |
| **Notification** | Slack | They asked for a leadership-channel "package ready" ping. |
| **Storage/audit** | Drive + Google Sheet (or Postgres at scale) | Cheap, transparent, traceable transcript → JSON → deck. |

---

## 4. Auditability & human-in-the-loop (explicitly required)

- Every run persists three linked artifacts: **raw transcript → structured JSON →
  deck**, each timestamped, so any recommendation can be traced to its source.
- The model emits **confidence notes** and a `provenance_notes` field flagging where
  it was uncertain.
- **Risk flags carry evidence** (quote/paraphrase from the transcript).
- **Mandatory human approval** gate before any external/broad distribution.

---

## 5. Two architecture options (as requested in the call)

- **Option A — Lightweight/low-code (recommended for phase one):** Drive + n8n +
  Whisper + GPT-4o + Slides API + Slack. Fastest to stand up, visual, maintainable by
  the ops analyst. Higher per-minute transcription cost but trivial volume.
- **Option B — Scalable custom:** Drive/GCS + Cloud Functions (Python) + Deepgram +
  GPT-4o + Slides API + Slack, with a Postgres audit table. Lower marginal cost, more
  engineering to maintain. Recommended only once volume/ROI is proven.

## 6. Scope & assumptions

- Phase one = **internal meeting intelligence only**; customer-facing support triage
  is a documented **phase two** (higher risk, deferred by the client).
- Inputs may be messy (mixed formats, typos) → explicit preprocessing/validation step.
- ~20–25 meetings/month, avg ~45 min. See `02_cost_estimate.md`.
- POC renders `.pptx` for zero-auth demoability; Google Slides is the production path.

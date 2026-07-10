# Part 2 — Technology Cost Estimate

Estimated **monthly recurring** technology cost for the phase-one workflow.
Figures are directional (list prices as of mid-2026) and meant for comparison, not
procurement. Client budget guardrail from the call: **< $1,500/month software**.

## Assumptions

| Assumption | Value | Source / rationale |
|---|---|---|
| Meetings processed / month | **20** (base) | Client said "20–25 that matter"; we model 20, plus a 40-meeting scale row |
| Avg meeting duration | **45 min** | Weekly leadership call is ~45 min |
| Transcription audio minutes / month | 20 × 45 = **900 min** | duration × volume |
| Transcript length | ~7.5k words ≈ **~10k tokens** input / meeting | ~150 wpm speech |
| LLM input tokens / meeting | ~11k (transcript + prompt) | transcript + system/user prompt |
| LLM output tokens / meeting | ~1.2k | structured JSON briefing |
| Deck + email generation | negligible token/API cost | Slides/Gmail API calls are free within quota |
| Human review | not a software cost | time saving is the ROI, see below |

## Per-unit rates used (list price, mid-2026)

| Service | Unit | Rate |
|---|---|---|
| OpenAI Whisper transcription | per audio minute | $0.006 |
| OpenAI GPT-4o input | per 1M tokens | $2.50 |
| OpenAI GPT-4o output | per 1M tokens | $10.00 |
| Deepgram Nova (scale alt.) | per audio minute | ~$0.0043 |

## Variable (usage) cost — scales with volume

| Line item | Formula (20 mtgs) | Monthly cost |
|---|---|---|
| Transcription (Whisper) | 900 min × $0.006 | **$5.40** |
| GPT-4o input | 20 × 11k × $2.50/1M | **$0.55** |
| GPT-4o output | 20 × 1.2k × $10/1M | **$0.24** |
| **Variable subtotal** | | **≈ $6.19 / month** |

> The AI/transcription usage is tiny at this volume — the real cost is the platform/
> tooling subscriptions below, not the API calls.

## Fixed / platform cost (does not scale with volume)

| Line item | Plan | Monthly cost |
|---|---|---|
| Orchestration — n8n (Option A) | Cloud Starter (or self-host ~$10 VPS) | $20–$50 |
| Google Workspace | already owned by client | $0 incremental |
| Slack | already owned by client | $0 incremental |
| Cloud storage (Drive/GCS overflow) | recordings + artifacts | $5–$15 |
| Logging/monitoring (light) | e.g. Better Stack free/Startups | $0–$25 |
| **Fixed subtotal** | | **≈ $25–$90 / month** |

## Total (Option A, low-code)

| Volume | Variable | Fixed | **Total / month** |
|---|---|---|---|
| **20 meetings** (base) | ~$6 | ~$25–$90 | **≈ $31 – $96** |
| **40 meetings** (2×) | ~$12 | ~$25–$90 | **≈ $37 – $102** |

**Comfortably under the $1,500/month guardrail** — headroom to add the phase-two
support use case later. Doubling meeting volume barely moves total cost because usage
is dominated by fixed tooling, not per-meeting API fees.

## Option B (scalable custom) note
Swapping n8n Cloud for Cloud Functions + Deepgram lowers marginal cost (~$0.004/min)
and platform cost, but adds engineering/maintenance overhead. Only worth it once
volume is far higher; not recommended for phase one.

## What scales with volume (watch items)
- **Transcription minutes** (linear with meeting count × duration) — largest variable driver.
- **LLM tokens** — grows with transcript length; long meetings cost more. Cap by chunking/truncation.
- **Storage** — recordings are the heaviest artifact; add a retention policy (e.g. purge raw media after 90 days, keep transcript + deck).

## One-time / excluded costs
- Setup & build (consultant time) — one-time, excluded per instructions.
- Human review time — an operational cost, offset by the 25–30 hrs/month of manual
  reporting the workflow removes (the ROI story).

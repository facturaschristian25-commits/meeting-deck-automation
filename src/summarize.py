"""AI inference step: turn a raw transcript into a structured summary.

Output schema (validated loosely before the deck is built):
{
  "meeting_title": str,
  "meeting_date": str,
  "participants": [str],
  "executive_summary": str,
  "objectives":   [{"title": str, "detail": str}]   # exactly 3
  "action_items": [{"action": str, "owner": str, "due": str}]  # exactly 3
  "next_steps":   [str],
  "risks_flags":  [{"flag": str, "evidence": str, "confidence": "high|med|low"}],
  "provenance_notes": str
}
"""
from __future__ import annotations

import json
import logging
import re

from config import CONFIG

log = logging.getLogger("summarize")

SYSTEM_PROMPT = """You are an operations analyst. You convert a raw meeting \
transcript into a concise, decision-ready briefing for company leadership.

Rules:
- Be specific and grounded ONLY in the transcript. Do NOT invent numbers, names, or facts.
- Actions must be business-oriented and operational (e.g. "Investigate Store 8 \
stockout pattern in the bedding category"), never generic (e.g. "improve communication").
- If the owner or due date of an action is not stated, use "Unassigned" / "TBD".
- Where you are uncertain, lower the confidence field rather than guessing.
- Return STRICT JSON matching the requested schema. No prose outside the JSON.
"""

USER_TEMPLATE = """Produce a leadership briefing as JSON with EXACTLY these keys:
meeting_title, meeting_date, participants, executive_summary, objectives,
action_items, next_steps, risks_flags, provenance_notes.

- executive_summary: 3-5 sentences.
- objectives: EXACTLY 3 items, each {{"title","detail"}}.
- action_items: EXACTLY 3 items, each {{"action","owner","due"}}.
- next_steps: 3-5 short strings.
- risks_flags: 0-4 items, each {{"flag","evidence","confidence"}} where evidence
  quotes or paraphrases the transcript so a human can trace the claim.
- provenance_notes: one sentence on where the model was uncertain.

TRANSCRIPT:
\"\"\"
{transcript}
\"\"\"
"""

REQUIRED_KEYS = {
    "meeting_title", "meeting_date", "participants", "executive_summary",
    "objectives", "action_items", "next_steps", "risks_flags", "provenance_notes",
}


def summarize(transcript: str, mock: bool = False) -> dict:
    """Return a structured summary dict. Uses a canned response when mock=True."""
    if mock:
        log.info("Mock mode: using canned structured summary (no API call).")
        summary = _mock_summary()
    else:
        summary = _summarize_with_llm(transcript)

    _validate(summary)
    summary = apply_business_rules(summary, transcript)
    return summary


def _summarize_with_llm(transcript: str) -> dict:
    if not CONFIG.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is required for summarization. "
            "Use --mock to run the pipeline offline with a canned summary."
        )
    from openai import OpenAI

    client = OpenAI(api_key=CONFIG.openai_api_key)
    log.info("Calling %s for structured summarization.", CONFIG.chat_model)
    resp = client.chat.completions.create(
        model=CONFIG.chat_model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(transcript=transcript)},
        ],
    )
    return json.loads(resp.choices[0].message.content)


def apply_business_rules(summary: dict, transcript: str) -> dict:
    """Deterministic 'AI + rules' layer requested in the discovery call.

    Example: if stock-out mentions cross a threshold, surface a merchandising flag
    with traceable evidence rather than relying on model intuition.
    """
    mentions = len(re.findall(r"out[- ]?of[- ]?stock|stockout|out of stock|low stock|ran out",
                              transcript, flags=re.IGNORECASE))
    if mentions >= CONFIG.stockout_threshold:
        summary.setdefault("risks_flags", []).append({
            "flag": "Recurring stock-out / low-stock signal (rule-based)",
            "evidence": f"'out of stock'-type phrasing appeared {mentions} times in the transcript.",
            "confidence": "med",
        })
    return summary


def _validate(summary: dict) -> None:
    missing = REQUIRED_KEYS - set(summary)
    if missing:
        raise ValueError(f"Summary missing required keys: {sorted(missing)}")
    for key, n in (("objectives", 3), ("action_items", 3)):
        if len(summary.get(key, [])) != n:
            log.warning("Expected %d %s, got %d (continuing).", n, key, len(summary.get(key, [])))


def _mock_summary() -> dict:
    """Canned summary grounded in the BrightLane discovery transcript.

    Lets the deck pipeline run end-to-end with no API key, for testing/demo.
    """
    return {
        "meeting_title": "BrightLane Retail — AI Automation Discovery Call",
        "meeting_date": "TBD",
        "participants": [
            "Sarah Kim (CEO)", "Marcus Lee (Director of Operations)",
            "Tina Patel (Ecommerce & CX Manager)", "Alex Rivera (AI Consultant)",
        ],
        "executive_summary": (
            "BrightLane Retail (14 stores + ecommerce) wants a practical, low-cost AI "
            "workflow, starting with weekly leadership/ops meetings. Marcus spends 15-20 "
            "hours/month manually assembling reports from Shopify, Lightspeed POS, and store "
            "notes; Tina's team handles 1,500-2,000 repetitive support messages/month. Phase "
            "one should transcribe meetings and generate an executive summary, objectives, "
            "grounded action items, and an editable deck/email, with mandatory human approval "
            "before distribution. The company values cost control (<$1,500/mo), explainability, "
            "and maintainability over sophistication."
        ),
        "objectives": [
            {"title": "Automate weekly leadership reporting",
             "detail": "Replace 25-30 hours/month of manual report assembly with a workflow that synthesizes and prioritizes, not just summarizes."},
            {"title": "Meeting intelligence with grounded outputs",
             "detail": "Transcribe recurring meetings and extract decisions, objectives, and action items with traceable evidence and confidence notes."},
            {"title": "Keep humans in the loop and control cost",
             "detail": "Mandatory human approval before anything goes out; stay within a <$1,500/month software budget for phase one."},
        ],
        "action_items": [
            {"action": "Stand up a Google Drive intake folder for recordings + optional notes/reports",
             "owner": "Marcus Lee", "due": "Before Q4 holiday planning (~3 months)"},
            {"action": "Build phase-one POC on 3 historical leadership-meeting recordings and evaluate quality, cost, and human-in-the-loop points",
             "owner": "Alex Rivera", "due": "TBD"},
            {"action": "Produce a directional cost estimate with a lightweight and a more scalable option to compare",
             "owner": "Alex Rivera", "due": "Follow-up"},
        ],
        "next_steps": [
            "Alex to send simple architecture, rough monthly costs, and POC recommendation.",
            "Turn on meeting recording consistently for weekly leadership/ops calls.",
            "Confirm approval workflow (Sarah/Marcus sign-off before distribution).",
            "Document phase-two scope for customer-support triage to build the internal case.",
        ],
        "risks_flags": [
            {"flag": "Inconsistent inputs / adoption",
             "evidence": "Managers use mixed formats (Google Form, email, Slack) and recordings aren't always on.",
             "confidence": "high"},
            {"flag": "Hallucination / ungrounded recommendations",
             "evidence": "Sarah: wants prioritization 'and ideally, not hallucinated nonsense'; asked for traceable outputs.",
             "confidence": "med"},
        ],
        "provenance_notes": "Meeting date not stated in transcript; owners/dues inferred from discussion and may need confirmation.",
    }

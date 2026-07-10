"""Formatting/delivery step: render the structured summary into a slide deck.

The POC writes a native, fully-editable .pptx (via python-pptx) so it runs with
zero cloud auth. The production target is Google Slides; see
`google_slides_instructions()` and docs/01_architecture.md for that path.
"""
from __future__ import annotations

import logging

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

log = logging.getLogger("deck")

BRAND = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT = RGBColor(0x2E, 0x86, 0xC1)
GRAY = RGBColor(0x55, 0x55, 0x55)


def build_pptx(summary: dict, out_path: str) -> str:
    """Render the deck and return the output path."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    _title_slide(prs, summary)
    _bullet_slide(prs, "Executive Summary", [summary["executive_summary"]])
    _numbered_slide(prs, "High-Level Objectives",
                    [f"{o['title']} — {o['detail']}" for o in summary["objectives"]])
    _numbered_slide(prs, "Action Items",
                    [f"{a['action']}  (Owner: {a['owner']}, Due: {a['due']})"
                     for a in summary["action_items"]])
    _bullet_slide(prs, "Next Steps", summary["next_steps"])
    if summary.get("risks_flags"):
        _bullet_slide(prs, "Risks & Flags (traceable)",
                      [f"[{r['confidence'].upper()}] {r['flag']} — {r['evidence']}"
                       for r in summary["risks_flags"]])

    prs.save(out_path)
    log.info("Wrote deck: %s", out_path)
    return out_path


def _add_title_bar(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.0))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.color.rgb = BRAND
    return slide


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _title_slide(prs, summary):
    slide = _blank(prs)
    box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.7), Inches(2.5))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = summary["meeting_title"]
    r.font.size = Pt(40)
    r.font.bold = True
    r.font.color.rgb = BRAND

    sub = tf.add_paragraph()
    sr = sub.add_run()
    sr.text = f"{summary.get('meeting_date', 'TBD')}  |  " + ", ".join(summary.get("participants", []))
    sr.font.size = Pt(14)
    sr.font.color.rgb = GRAY

    foot = slide.shapes.add_textbox(Inches(0.8), Inches(6.7), Inches(11.7), Inches(0.5))
    fr = foot.text_frame.paragraphs[0].add_run()
    fr.text = "Auto-generated draft — human review required before distribution."
    fr.font.size = Pt(11)
    fr.font.italic = True
    fr.font.color.rgb = ACCENT


def _bullet_slide(prs, title, bullets):
    slide = _blank(prs)
    _add_title_bar(slide, title)
    body = slide.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(12.0), Inches(5.4))
    tf = body.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = f"•  {b}"
        run.font.size = Pt(18)
        run.font.color.rgb = GRAY
        p.space_after = Pt(12)


def _numbered_slide(prs, title, items):
    slide = _blank(prs)
    _add_title_bar(slide, title)
    body = slide.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(12.0), Inches(5.4))
    tf = body.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        num = p.add_run()
        num.text = f"{i + 1}.  "
        num.font.size = Pt(18)
        num.font.bold = True
        num.font.color.rgb = ACCENT
        run = p.add_run()
        run.text = item
        run.font.size = Pt(18)
        run.font.color.rgb = GRAY
        p.space_after = Pt(14)


def google_slides_instructions() -> str:
    """Production path: same `summary` dict maps onto Slides API batchUpdate calls.

    Steps (documented, not executed in the POC):
      1. Auth with a Google Cloud service account (Slides + Drive scopes).
      2. slides.presentations.create -> presentationId.
      3. For each slide, createSlide + insertText requests via
         presentations.batchUpdate, reusing the same field mapping as build_pptx.
      4. drive.permissions.create to share, then post the link to Slack/email.
    """
    return google_slides_instructions.__doc__

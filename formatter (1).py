"""
Output formatters — Markdown (default) and PDF.
"""

import os
import textwrap
from datetime import datetime, timezone


def _header_block(url: str, language: str | None) -> str:
    """Shared metadata header used by both formatters."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"- **Source URL:** {url}",
        f"- **Transcribed on:** {now}",
    ]
    if language:
        lines.append(f"- **Detected language:** {language}")
    return "\n".join(lines)


# ── Markdown ────────────────────────────────────────────────────────────

def to_markdown(result: dict, url: str, out_path: str | None = None) -> str:
    """Write the transcription to a Markdown file.

    Parameters
    ----------
    result : dict
        Whisper result dict (``text``, ``segments``, ``language``).
    url : str
        Original source URL (included in the header).
    out_path : str | None
        Output ``.md`` file path.  Defaults to ``transcription.md``
        in the current directory.

    Returns
    -------
    str
        The absolute path to the written Markdown file.
    """
    if out_path is None:
        out_path = "transcription.md"

    language = result.get("language")
    segments = result.get("segments", [])

    lines: list[str] = []
    lines.append("# Video Transcription\n")
    lines.append(_header_block(url, language))
    lines.append("\n---\n")

    # Full text section
    lines.append("## Full Text\n")
    lines.append(result.get("text", "").strip())
    lines.append("")

    # Timestamped segments
    if segments:
        lines.append("\n---\n")
        lines.append("## Timestamped Segments\n")
        lines.append("| Start | End | Text |")
        lines.append("|------:|----:|------|")
        for seg in segments:
            start = _fmt_time(seg["start"])
            end = _fmt_time(seg["end"])
            text = seg["text"].strip().replace("|", "\\|")
            lines.append(f"| {start} | {end} | {text} |")
        lines.append("")

    content = "\n".join(lines)
    out_path = os.path.abspath(out_path)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(content)

    print(f"[formatter] Markdown saved → {out_path}")
    return out_path


# ── PDF ─────────────────────────────────────────────────────────────────

def to_pdf(result: dict, url: str, out_path: str | None = None) -> str:
    """Write the transcription to a PDF file.

    Parameters
    ----------
    result : dict
        Whisper result dict.
    url : str
        Original source URL.
    out_path : str | None
        Output ``.pdf`` file path.  Defaults to ``transcription.pdf``.

    Returns
    -------
    str
        The absolute path to the written PDF file.
    """
    from fpdf import FPDF

    if out_path is None:
        out_path = "transcription.pdf"

    language = result.get("language")
    segments = result.get("segments", [])

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Video Transcription", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Metadata
    pdf.set_font("Helvetica", "", 10)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pdf.cell(0, 6, f"Source URL: {url}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Transcribed on: {now}", new_x="LMARGIN", new_y="NEXT")
    if language:
        pdf.cell(0, 6, f"Detected language: {language}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Divider
    pdf.set_draw_color(180, 180, 180)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # Full text
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "Full Text", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    full_text = result.get("text", "").strip()
    for paragraph in textwrap.wrap(full_text, width=95):
        pdf.multi_cell(0, 6, paragraph)
    pdf.ln(6)

    # Timestamped segments
    if segments:
        pdf.set_draw_color(180, 180, 180)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "Timestamped Segments", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(22, 7, "Start", border=1, align="C")
        pdf.cell(22, 7, "End", border=1, align="C")
        pdf.cell(0, 7, "Text", border=1, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 9)
        for seg in segments:
            start = _fmt_time(seg["start"])
            end = _fmt_time(seg["end"])
            text = seg["text"].strip()
            # Calculate row height based on text length
            row_h = 6 * max(1, len(text) // 80 + 1)
            y_before = pdf.get_y()
            # Check page break
            if y_before + row_h > pdf.h - 20:
                pdf.add_page()
            pdf.cell(22, row_h, start, border=1, align="C")
            pdf.cell(22, row_h, end, border=1, align="C")
            x = pdf.get_x()
            w = pdf.w - pdf.r_margin - x
            pdf.multi_cell(w, 6, text, border=1)
            # Realign if multi_cell used less height
            pdf.set_y(max(pdf.get_y(), y_before + row_h))

    out_path = os.path.abspath(out_path)
    pdf.output(out_path)
    print(f"[formatter] PDF saved → {out_path}")
    return out_path


# ── Helpers ─────────────────────────────────────────────────────────────

def _fmt_time(seconds: float) -> str:
    """Format seconds as ``HH:MM:SS``."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"

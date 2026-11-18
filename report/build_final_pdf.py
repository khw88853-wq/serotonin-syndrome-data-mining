"""Render the English supplement and merge it with the preserved main report."""

import argparse
from pathlib import Path
import re
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MAIN = HERE / "main_report_solar_pro4_preserved.pdf"
SOURCE = HERE / "latest_analysis_supplement.md"
WIDTH, HEIGHT = 595.32, 841.92
MARGIN = 48
BODY_WIDTH = WIDTH - 2 * MARGIN
INK = HexColor("#17293c")
MUTED = HexColor("#43586b")
ACCENT = HexColor("#146b67")
STYLES = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=25, leading=29, textColor=INK),
    "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=ACCENT),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=11, leading=15, textColor=INK),
    "source": ParagraphStyle("source", fontName="Helvetica-Oblique", fontSize=9, leading=12,
                             textColor=MUTED, splitLongWords=True),
    "intro": ParagraphStyle("intro", fontName="Helvetica-Oblique", fontSize=10.5, leading=15, textColor=MUTED),
}
MAX_IMAGE_HEIGHT = {"gene_evidence_matrix.png": 350, "integrated_network.png": 365, "string_network.png": 272}


def paragraph(block):
    if block.startswith("# "):
        return Paragraph(escape(block[2:]), STYLES["title"])
    if block.startswith("## "):
        return Paragraph(escape(block[3:]), STYLES["heading"])
    if block.startswith("*") and not block.startswith("**"):
        style = "source" if block.startswith("*Sources:") else "intro"
        return Paragraph(escape(block.strip("*")), STYLES[style])
    markup = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escape(block))
    markup = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', markup)
    return Paragraph(markup, STYLES["body"])


def render_supplement(path, sections):
    with path.open("xb") as stream:
        canvas = Canvas(stream, pagesize=(WIDTH, HEIGHT), invariant=True, pageCompression=True)
        canvas.setTitle("Cross-Database Evidence Update")
        canvas.setAuthor("Codex (supplement preparation)")
        for index, section in enumerate(sections, start=1):
            canvas.setFillColor(ACCENT)
            canvas.setFont("Helvetica-Bold", 9)
            canvas.drawString(MARGIN, HEIGHT - 43, "DATA MINING FINAL PROJECT / CODEX SUPPLEMENT")
            canvas.setStrokeColor(ACCENT)
            canvas.line(MARGIN, HEIGHT - 52, WIDTH - MARGIN, HEIGHT - 52)
            canvas.line(MARGIN, 45, WIDTH - MARGIN, 45)
            canvas.setFillColor(MUTED)
            canvas.setFont("Helvetica", 9)
            canvas.drawString(MARGIN, 30, f"Supplement {index} of {len(sections)}")
            canvas.drawRightString(WIDTH - MARGIN, 30, f"Submission page {16 + index}")
            y = HEIGHT - 72
            for block in section.strip().split("\n\n"):
                fig = re.fullmatch(r"!\[[^\]]*\]\(([^)]+)\)", block)
                if fig:
                    image_path = ROOT / fig[1]
                    image = ImageReader(str(image_path))
                    width, height = image.getSize()
                    scale = min(BODY_WIDTH / width, MAX_IMAGE_HEIGHT[image_path.name] / height)
                    w, h = width * scale, height * scale
                    y -= h
                    if y < 60:
                        raise ValueError(f"Image exceeds space on supplement page {index}")
                    canvas.drawImage(image, (WIDTH - w) / 2, y, width=w, height=h, mask="auto")
                else:
                    item = paragraph(block)
                    _, h = item.wrap(BODY_WIDTH, HEIGHT)
                    y -= h
                    if y < 60:
                        raise ValueError(f"Text exceeds space on supplement page {index}")
                    item.drawOn(canvas, MARGIN, y)
                y -= 11
            canvas.showPage()
        canvas.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    output = parser.parse_args().output_dir
    sections = SOURCE.read_text(encoding="utf-8").split("\n---\n")
    main_report = PdfReader(MAIN)
    if len(main_report.pages) != 16 or len(sections) != 4:
        raise ValueError("Expected the 16-page main report and four supplement pages")
    output.mkdir()
    supplement = output / "latest_analysis_supplement.pdf"
    render_supplement(supplement, sections)
    writer = PdfWriter()
    writer.append(main_report, outline_item="Preserved Solar Pro4 main report")
    writer.append(supplement, outline_item="Cross-database evidence update (Codex)")
    writer.add_metadata({
        "/Title": "Data Mining Final Project: Serotonin Syndrome Evidence",
        "/Author": "Solar Pro4 (preserved main prose); Codex (supplement preparation)",
        "/Subject": "Preserved main report and verified November 16 analysis supplement",
    })
    with (output / "data_mining_final_submission.pdf").open("xb") as stream:
        writer.write(stream)


if __name__ == "__main__":
    main()

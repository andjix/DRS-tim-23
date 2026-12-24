"""PDF report: the function that runs in a separate process and builds the document.

The process gets ready data and returns the PDF through a Queue. It does not open
a connection to the database or Redis, so nothing is shared with the Engine.
"""

import logging
import os
from io import BytesIO
from multiprocessing import Queue, current_process
from typing import Any, Dict, List
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

logger = logging.getLogger(__name__)

# The fonts built into PDF do not have the letters č, ć and đ, so DejaVu is embedded.
FONTS_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "fonts")
FONT = "DejaVuSans"
FONT_BOLD = "DejaVuSans-Bold"

HEADER_COLOR = colors.HexColor("#2f5d3a")
LINE_COLOR = colors.HexColor("#c8d1c8")


def build_report_pdf(data: Dict[str, Any], result_queue: Queue) -> None:
    """Target of the report process: puts the PDF (bytes) into the queue, or None after an error."""
    # A new process has no logging settings of the Engine, so it sets its own.
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    process = current_process()
    try:
        pdf = create_pdf(data)
        logger.info("Process %s (pid %s) built the report", process.name, process.pid)
    except Exception as e:
        # Without an answer the Engine would wait until the timeout.
        logger.exception("The PDF report was not built: %s", e)
        pdf = None
    result_queue.put(pdf)


def create_pdf(data: Dict[str, Any]) -> bytes:
    """Creates the document in memory: {generated_at, top_authors} -> PDF."""
    for name in (FONT, FONT_BOLD):
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS_FOLDER, f"{name}.ttf")))

    title = ParagraphStyle("title", fontName=FONT_BOLD, fontSize=18, leading=24)
    heading = ParagraphStyle("heading", fontName=FONT_BOLD, fontSize=13, leading=20, spaceBefore=14)
    text = ParagraphStyle("text", fontName=FONT, fontSize=10, leading=14)

    content: List[Flowable] = [
        Paragraph("Izveštaj o planinarskoj platformi", title),
        Paragraph(f"Napravljen: {data['generated_at']}", text),
        Paragraph("Najbolje ocenjeni autori", heading),
        Spacer(1, 0.2 * cm),
    ]
    if data["top_authors"]:
        content.append(_authors_table(data["top_authors"]))
    else:
        content.append(Paragraph("Još nema ocenjenih autora.", text))
    # TODO (Jeftić, after crossings): the most visited mountain range and the number of crossings.

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Izveštaj o planinarskoj platformi",
    )
    document.build(content)
    return buffer.getvalue()


def _authors_table(authors: List[Dict[str, Any]]) -> Table:
    """Table with the place, name, average rating and number of ratings of every author."""
    # The name is a paragraph, so a long one wraps; "<" and "&" in it must be escaped.
    name_style = ParagraphStyle("name", fontName=FONT, fontSize=10, leading=13)
    rows: List[List[Any]] = [["Mesto", "Autor", "Prosečna ocena", "Broj ocena"]]
    for place, author in enumerate(authors, start=1):
        rows.append(
            [
                f"{place}.",
                Paragraph(escape(f"{author['first_name']} {author['last_name']}"), name_style),
                f"{author['avg_rating']:.2f}",
                str(author["ratings_count"]),
            ]
        )

    table = Table(rows, colWidths=[2 * cm, 8 * cm, 4 * cm, 3 * cm], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTNAME", (0, 1), (-1, -1), FONT),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BACKGROUND", (0, 0), (-1, 0), HEADER_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("LINEBELOW", (0, 1), (-1, -1), 0.5, LINE_COLOR),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table

"""Task 1 - one load_document(path) for PDF (with OCR), DOCX, Excel and HTML.
Returns [{"text", "source", "page_or_section"}]."""
import io
import os
from html.parser import HTMLParser
from pathlib import Path

import pymupdf
import pytesseract
from docx import Document
from openpyxl import load_workbook
from PIL import Image

from app.config import settings

if os.path.exists(settings.TESSERACT_CMD):
    pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD

OCR_MIN_CHARS = 20


def _item(text, path, where):
    return {"text": text.strip(), "source": path.name, "page_or_section": where}


def _load_pdf(path):
    items = []
    with pymupdf.open(path) as pdf:
        for number, page in enumerate(pdf, 1):
            text, where = page.get_text(), f"page {number}"
            if len(text.strip()) < OCR_MIN_CHARS:          # scanned page -> OCR fallback
                png = page.get_pixmap(dpi=300).tobytes("png")
                text, where = pytesseract.image_to_string(Image.open(io.BytesIO(png))), f"page {number} (OCR)"
            items.append(_item(text, path, where))
    return items


def _load_docx(path):
    items, heading, lines = [], "intro", []
    for p in Document(path).paragraphs:
        if p.style.name.startswith(("Heading", "Title")):
            if lines:
                items.append(_item(f"{heading}. " + " ".join(lines), path, heading))
            heading, lines = p.text, []
        elif p.text.strip():
            lines.append(p.text)
    if lines:
        items.append(_item(f"{heading}. " + " ".join(lines), path, heading))
    return items


def _load_excel(path):
    items = []
    book = load_workbook(path, read_only=True, data_only=True)
    for sheet in book.worksheets:
        rows = list(sheet.iter_rows(values_only=True))
        header = rows[0]
        for i, row in enumerate(rows[1:], 2):
            text = f"{sheet.title}: " + "; ".join(f"{h} = {v}" for h, v in zip(header, row))
            items.append(_item(text, path, f"sheet {sheet.title} row {i}"))
    book.close()
    return items


class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], False

    def handle_starttag(self, tag, attrs):
        self.skip = tag in ("script", "style")

    def handle_endtag(self, tag):
        self.skip = False

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())


def _load_html(path):
    parser = _HTMLText()
    parser.feed(path.read_text(encoding="utf-8"))
    return [_item(" ".join(parser.parts), path, "html body")]


LOADERS = {".pdf": _load_pdf, ".docx": _load_docx, ".xlsx": _load_excel, ".html": _load_html}


def load_document(path) -> list[dict]:
    path = Path(path)
    if path.suffix.lower() not in LOADERS:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    return [i for i in LOADERS[path.suffix.lower()](path) if i["text"]]

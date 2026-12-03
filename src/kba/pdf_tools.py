"""Read-only helpers for inspecting the KBA survey PDF.

The PDF is only ever opened for reading. Anything produced (page text, table rows, images,
rendered pages) goes to a separate output folder, by default ``data/interim/kba``.
``fitz`` (PyMuPDF) and ``pdfplumber`` are imported inside the functions that need them.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.config import INTERIM_DIR, RAW_DIR

PDF_PATH = RAW_DIR / "KBA-Customer-Satisfaction-Survey-Report-2024.pdf"
KBA_INTERIM_DIR = INTERIM_DIR / "kba"
RESULT_PAGES = range(12, 32)  # demographic, satisfaction, channel, complaint and loyalty pages


def pdf_available(path: Path = PDF_PATH) -> bool:
    return Path(path).exists()


def page_overview(doc) -> pd.DataFrame:
    """Text length, word count and embedded image count for every page."""
    rows = []
    for number, page in enumerate(doc, start=1):
        text = page.get_text("text")
        rows.append({"page_number": number, "text_length": len(text),
                     "word_count": len(text.split()), "image_count": len(page.get_images(full=True))})
    return pd.DataFrame(rows)


def page_text(doc) -> pd.DataFrame:
    """Full text of every page, keeping the PDF page number."""
    return pd.DataFrame([{"page_number": number, "page_text": page.get_text("text")}
                         for number, page in enumerate(doc, start=1)])


def extract_table_rows(pdf_path: Path = PDF_PATH) -> pd.DataFrame:
    """Every table row pdfplumber finds, with page, table and row numbers."""
    import pdfplumber

    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            for table_number, table in enumerate(page.extract_tables(), start=1):
                for row_number, row in enumerate(table or [], start=1):
                    rows.append({"page_number": page_number, "table_number": table_number,
                                 "row_number": row_number, "row_data": row})
    return pd.DataFrame(rows, columns=["page_number", "table_number", "row_number", "row_data"])


def extract_images(doc, image_dir: Path) -> pd.DataFrame:
    """Save embedded images and return an inventory of them."""
    image_dir = Path(image_dir)
    image_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for page_number, page in enumerate(doc, start=1):
        for image_number, image in enumerate(page.get_images(full=True), start=1):
            data = doc.extract_image(image[0])
            filename = f"page_{page_number}_image_{image_number}.{data['ext']}"
            (image_dir / filename).write_bytes(data["image"])
            rows.append({"page_number": page_number, "image_number": image_number,
                         "filename": filename, "image_path": str(image_dir / filename)})
    return pd.DataFrame(rows, columns=["page_number", "image_number", "filename", "image_path"])


def render_pages(doc, pages, render_dir: Path, zoom: int = 2) -> pd.DataFrame:
    """Render pages to PNG so the charts can be read by eye."""
    import fitz

    render_dir = Path(render_dir)
    render_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for number in pages:
        path = render_dir / f"page_{number}.png"
        doc[number - 1].get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).save(path)
        rows.append({"page_number": number, "image_path": str(path)})
    return pd.DataFrame(rows, columns=["page_number", "image_path"])


def inspect_source(pdf_path: Path = PDF_PATH, output_dir: Path = KBA_INTERIM_DIR,
                   pages=RESULT_PAGES) -> dict:
    """Run the whole inspection and save the working files under ``output_dir``.

    Returns the page overview, extracted text, table rows, image inventory and rendered-page list.
    """
    import fitz

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with fitz.open(pdf_path) as doc:
        overview, text = page_overview(doc), page_text(doc)
        images = extract_images(doc, output_dir / "images")
        rendered = render_pages(doc, [p for p in pages if p <= len(doc)], output_dir / "rendered_pages")
        metadata = dict(doc.metadata or {})
    tables = extract_table_rows(pdf_path)

    text.to_csv(output_dir / "kba_extracted_text.csv", index=False, encoding="utf-8")
    (output_dir / "kba_extracted_tables.json").write_text(
        json.dumps(tables.to_dict("records"), ensure_ascii=False, indent=2), encoding="utf-8")
    return {"metadata": metadata, "overview": overview, "text": text, "tables": tables,
            "images": images, "rendered": rendered}

import os
from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".pptx", ".xlsx", ".txt", ".md"}


def supported(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS


def extract_text(path: str | Path) -> str:
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _pdf_text(path)
    if ext == ".docx":
        return _docx_text(path)
    if ext == ".pptx":
        return _pptx_text(path)
    if ext == ".xlsx":
        return _xlsx_text(path)
    if ext in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace")
    raise ValueError(f"Unsupported document format: {ext}")


def _pdf_text(path: Path) -> str:
    import fitz

    parts = []
    with fitz.open(path) as doc:
        for page in doc:
            parts.append(page.get_text())
    return "\n".join(parts)


def _docx_text(path: Path) -> str:
    from docx import Document

    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def _pptx_text(path: Path) -> str:
    from pptx import Presentation

    prs = Presentation(path)
    parts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def _xlsx_text(path: Path) -> str:
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    parts = []
    for ws in wb.worksheets:
        parts.append(f"[Feuille: {ws.title}]")
        for row in ws.iter_rows(values_only=True):
            parts.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(parts)


def extract_images(path: str | Path, out_dir: str | Path) -> list[str]:
    path = Path(path)
    if path.suffix.lower() != ".pdf":
        return []
    import fitz

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    with fitz.open(path) as doc:
        for page_index, page in enumerate(doc):
            for image_index, info in enumerate(page.get_images(full=True)):
                xref = info[0]
                pix = fitz.Pixmap(doc, xref)
                if pix.n - pix.alpha > 3:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                target = out / f"{path.stem}_p{page_index + 1}_img{image_index + 1}.png"
                pix.save(target)
                saved.append(str(target))
    return saved

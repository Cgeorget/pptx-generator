from pathlib import Path

from pptx import Presentation

from .content import Deck, Slide
from .diagrams import render_diagram

LAYOUT_BY_KIND = {
    "title": "TPL_LAYOUT_FIRST_PAGE",
    "agenda": "TPL_LAYOUT_TOC",
    "section": "TPL_LAYOUT_SECTION",
    "content": "TPL_LAYOUT_CONTENT",
    "table": "TPL_LAYOUT_CONTENT_WITH_TABLE",
    "diagram": "TPL_LAYOUT_CONTENT",
    "image": "TPL_LAYOUT_CONTENT_WITH_IMAGE",
}

FALLBACK_KEYWORDS = {
    "title": ["title slide", "first page", "couverture"],
    "agenda": ["toc", "sommaire", "agenda"],
    "section": ["section header", "section", "chapitre"],
    "content": ["title and content", "content"],
    "table": ["title and content", "content"],
    "diagram": ["title and content", "content"],
    "image": ["two content", "title and content", "content"],
}


def _find_layout(prs: Presentation, kind: str):
    wanted = LAYOUT_BY_KIND.get(kind, "").lower()
    for layout in prs.slide_layouts:
        if layout.name.lower() == wanted:
            return layout
    for keyword in FALLBACK_KEYWORDS.get(kind, ["title and content"]):
        for layout in prs.slide_layouts:
            if keyword in layout.name.lower():
                return layout
    return prs.slide_layouts[-1]


def _placeholder(slide, name: str | None = None, idx: int | None = None):
    for shape in slide.placeholders:
        if name is not None and shape.name == name:
            return shape
        if idx is not None and shape.placeholder_format.idx == idx:
            return shape
    return None


def _set_text(shape, text: str) -> None:
    if shape is not None and shape.has_text_frame:
        shape.text_frame.text = text


def _set_bullets(shape, bullets: list[str]) -> None:
    if shape is None or not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.clear()
    for i, bullet in enumerate(bullets):
        paragraph = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        paragraph.text = bullet


def _fill_table_placeholder(slide, table, ph) -> None:
    left, top, width, height = ph.left, ph.top, ph.width, ph.height
    cols = len(table.headers) or max((len(r) for r in table.rows), default=1)
    rows = len(table.rows) + 1
    graphic = slide.shapes.add_table(rows, cols, left, top, width, height)
    grid = graphic.table
    for c, header in enumerate(table.headers):
        grid.cell(0, c).text = header
    for r, row in enumerate(table.rows, start=1):
        for c, value in enumerate(row):
            if c < cols:
                grid.cell(r, c).text = value
    ph._element.getparent().remove(ph._element)


def _build_slide(prs: Presentation, slide_def: Slide, image_dir: Path | None) -> None:
    layout = _find_layout(prs, slide_def.kind)
    slide = prs.slides.add_slide(layout)
    title_ph = _placeholder(slide, idx=0)
    _set_text(title_ph, slide_def.title)

    if slide_def.kind == "title":
        _set_text(_placeholder(slide, idx=1), slide_def.subtitle or (slide_def.bullets[0] if slide_def.bullets else ""))
        rest = slide_def.bullets[1:] if slide_def.subtitle or slide_def.bullets else slide_def.bullets
        for idx, text in zip((13, 14), rest):
            _set_text(_placeholder(slide, idx=idx), text)
    elif slide_def.kind == "agenda":
        body = _placeholder(slide, name="TPL_TOC_CHAPTERS") or _placeholder(slide, idx=2) or _placeholder(slide, idx=13)
        _set_bullets(body, slide_def.bullets)
    elif slide_def.kind == "section":
        _set_text(_placeholder(slide, name="TPL_SECTION_NUMBER") or _placeholder(slide, idx=1), slide_def.number)
        _set_text(_placeholder(slide, name="TPL_SECTION_SUBTITLE") or _placeholder(slide, idx=13), slide_def.bullets[0] if slide_def.bullets else "")
    elif slide_def.kind == "content":
        _set_bullets(_placeholder(slide, name="TPL_CONTENT_BODY") or _placeholder(slide, idx=32), slide_def.bullets)
    elif slide_def.kind == "table" and slide_def.table is not None:
        _set_text(_placeholder(slide, name="TPL_CONTENT_TABLE_TITLE") or _placeholder(slide, idx=33), slide_def.caption or slide_def.table.title)
        _set_bullets(_placeholder(slide, name="TPL_CONTENT_BODY") or _placeholder(slide, idx=32), slide_def.bullets)
        table_ph = _placeholder(slide, name="TPL_CONTENT_TABLE") or _placeholder(slide, idx=34)
        if table_ph is not None:
            _fill_table_placeholder(slide, slide_def.table, table_ph)
    elif slide_def.kind == "diagram" and slide_def.diagram is not None:
        body = _placeholder(slide, name="TPL_CONTENT_BODY") or _placeholder(slide, idx=32)
        if body is not None:
            render_diagram(slide, slide_def.diagram, body.left, body.top, body.width, body.height)
            body._element.getparent().remove(body._element)
    elif slide_def.kind == "image":
        _set_bullets(_placeholder(slide, name="TPL_CONTENT_BODY") or _placeholder(slide, idx=32), slide_def.bullets)
        _set_text(_placeholder(slide, name="TPL_CONTENT_IMAGE_TITLE") or _placeholder(slide, idx=33), slide_def.caption)
        picture_ph = _placeholder(slide, name="TPL_CONTENT_IMAGE") or _placeholder(slide, idx=14)
        if picture_ph is not None and slide_def.image:
            candidate = Path(slide_def.image)
            image_path = candidate if candidate.exists() else (image_dir / candidate.name if image_dir else None)
            if image_path is not None and Path(image_path).exists():
                picture_ph.insert_picture(str(image_path))


def _clear_slides(prs: Presentation) -> None:
    sld_id_list = prs.slides._sldIdLst
    for sld_id in list(sld_id_list):
        r_id = sld_id.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        prs.part.drop_rel(r_id)
        sld_id_list.remove(sld_id)


def build_presentation(template_path: str | Path, deck: Deck, image_dir: str | Path | None = None) -> Presentation:
    prs = Presentation(str(template_path))
    _clear_slides(prs)
    image_path = Path(image_dir) if image_dir else None
    for slide_def in deck.slides:
        _build_slide(prs, slide_def, image_path)
    return prs

from pathlib import Path

from pptx_gen.builder import build_presentation
from pptx_gen.content import parse_deck

TEMPLATE = Path(__file__).parent.parent / "template_fr.pptx"

PAYLOAD = {
    "title": "Deck test",
    "slides": [
        {"kind": "title", "title": "Deck test", "subtitle": "sous-titre", "bullets": ["2025-01-01", "Auteur"]},
        {"kind": "agenda", "title": "Sommaire", "bullets": ["Intro", "Donnees"]},
        {"kind": "section", "title": "Intro", "number": "01", "bullets": ["presentation"]},
        {"kind": "content", "title": "Contexte", "bullets": ["point 1", "point 2"]},
        {"kind": "table", "title": "Chiffres", "caption": "source", "table": {"headers": ["a", "b"], "rows": [["1", "2"], ["3", "4"]]}},
        {
            "kind": "diagram",
            "title": "Flux",
            "diagram": {
                "nodes": [{"id": "a", "label": "Debut"}, {"id": "b", "label": "Fin"}],
                "edges": [{"source": "a", "target": "b"}],
            },
        },
    ],
}


def test_build_presentation_with_template():
    deck = parse_deck(PAYLOAD)
    prs = build_presentation(TEMPLATE, deck)
    slides = list(prs.slides)
    assert len(slides) == 6
    assert slides[0].slide_layout.name == "TPL_LAYOUT_FIRST_PAGE"
    assert slides[1].slide_layout.name == "TPL_LAYOUT_TOC"
    assert slides[2].slide_layout.name == "TPL_LAYOUT_SECTION"
    assert slides[3].slide_layout.name == "TPL_LAYOUT_CONTENT"
    assert slides[4].slide_layout.name == "TPL_LAYOUT_CONTENT_WITH_TABLE"
    assert slides[0].shapes.title.text_frame.text == "Deck test"
    tables = [s for sh in slides[4].shapes if sh.has_table for s in [sh]]
    assert len(tables) == 1
    assert tables[0].table.cell(1, 1).text == "2"
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    diagram_shapes = [
        sh
        for sh in slides[5].shapes
        if sh.shape_type in (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.LINE)
    ]
    assert len(diagram_shapes) >= 3

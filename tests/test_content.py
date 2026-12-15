import json

import pytest

from pptx_gen.content import parse_deck


def test_parse_full_deck():
    payload = {
        "title": "Demo",
        "slides": [
            {"kind": "title", "title": "Demo", "bullets": ["sous-titre"]},
            {"kind": "agenda", "title": "Sommaire", "bullets": ["A", "B"]},
            {"kind": "section", "title": "A"},
            {"kind": "content", "title": "C", "bullets": ["p1", "p2"]},
            {"kind": "table", "title": "T", "table": {"headers": ["x", "y"], "rows": [["1", "2"]]}},
            {
                "kind": "diagram",
                "title": "D",
                "diagram": {
                    "nodes": [{"id": "n1", "label": "a"}, {"id": "n2", "label": "b", "shape": "diamond"}],
                    "edges": [{"source": "n1", "target": "n2", "label": "lien"}],
                },
            },
            {"kind": "image", "title": "I", "image": "img.png", "bullets": ["legende"]},
        ],
    }
    deck = parse_deck(json.dumps(payload))
    assert deck.title == "Demo"
    assert len(deck.slides) == 7
    assert deck.slides[4].table.headers == ["x", "y"]
    assert deck.slides[5].diagram.nodes[1].shape == "diamond"
    assert deck.slides[5].diagram.edges[0].label == "lien"


def test_unknown_kind_rejected():
    with pytest.raises(ValueError):
        parse_deck({"slides": [{"kind": "video"}]})


def test_missing_slides_rejected():
    with pytest.raises(ValueError):
        parse_deck({"title": "x"})

import json
from dataclasses import dataclass, field
from typing import Any

SLIDE_KINDS = {"title", "agenda", "section", "content", "table", "diagram", "image"}
DIAGRAM_SHAPES = {"rounded", "rect", "ellipse", "diamond"}


@dataclass
class DiagramNode:
    id: str
    label: str
    shape: str = "rounded"


@dataclass
class DiagramEdge:
    source: str
    target: str
    label: str = ""


@dataclass
class Diagram:
    title: str = ""
    nodes: list[DiagramNode] = field(default_factory=list)
    edges: list[DiagramEdge] = field(default_factory=list)


@dataclass
class Table:
    title: str = ""
    headers: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)


@dataclass
class Slide:
    kind: str
    title: str = ""
    bullets: list[str] = field(default_factory=list)
    table: Table | None = None
    diagram: Diagram | None = None
    image: str = ""
    subtitle: str = ""
    number: str = ""
    caption: str = ""


@dataclass
class Deck:
    title: str
    slides: list[Slide] = field(default_factory=list)


def _as_str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]


def parse_deck(payload: str | dict) -> Deck:
    data = json.loads(payload) if isinstance(payload, str) else payload
    if not isinstance(data, dict) or "slides" not in data:
        raise ValueError("LLM payload must be a JSON object with a 'slides' array")
    slides: list[Slide] = []
    for raw in data["slides"]:
        if not isinstance(raw, dict):
            raise ValueError("Each slide must be a JSON object")
        kind = str(raw.get("kind", "content"))
        if kind not in SLIDE_KINDS:
            raise ValueError(f"Unknown slide kind: {kind!r}")
        table = None
        if raw.get("table"):
            t = raw["table"]
            table = Table(
                title=str(t.get("title", "")),
                headers=_as_str_list(t.get("headers")),
                rows=[_as_str_list(r) for r in t.get("rows", [])],
            )
        diagram = None
        if raw.get("diagram"):
            d = raw["diagram"]
            nodes = []
            for n in d.get("nodes", []):
                shape = str(n.get("shape", "rounded"))
                if shape not in DIAGRAM_SHAPES:
                    shape = "rounded"
                nodes.append(
                    DiagramNode(id=str(n.get("id", "")), label=str(n.get("label", "")), shape=shape)
                )
            edges = [
                DiagramEdge(
                    source=str(e.get("source", "")),
                    target=str(e.get("target", "")),
                    label=str(e.get("label", "")),
                )
                for e in d.get("edges", [])
            ]
            diagram = Diagram(title=str(d.get("title", "")), nodes=nodes, edges=edges)
        slides.append(
            Slide(
                kind=kind,
                title=str(raw.get("title", "")),
                bullets=_as_str_list(raw.get("bullets")),
                table=table,
                diagram=diagram,
                image=str(raw.get("image", "")),
                subtitle=str(raw.get("subtitle", "")),
                number=str(raw.get("number", "")),
                caption=str(raw.get("caption", "")),
            )
        )
    return Deck(title=str(data.get("title", "")), slides=slides)

from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.util import Emu, Pt

from .content import Diagram, DiagramNode

SHAPE_MAP = {
    "rounded": MSO_SHAPE.ROUNDED_RECTANGLE,
    "rect": MSO_SHAPE.RECTANGLE,
    "ellipse": MSO_SHAPE.OVAL,
    "diamond": MSO_SHAPE.DIAMOND,
}


def _add_arrow(connector) -> None:
    line = connector.line._get_or_add_ln()
    from pptx.oxml.ns import qn

    tail = line.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    line.append(tail)


def render_diagram(slide, diagram: Diagram, left: int, top: int, width: int, height: int) -> None:
    nodes = diagram.nodes
    if not nodes:
        return
    cols = max(1, int(len(nodes) ** 0.5 + 0.5))
    rows = (len(nodes) + cols - 1) // cols
    margin = Emu(int(width * 0.05))
    cell_w = Emu(int((width - 2 * margin) / cols))
    cell_h = Emu(int((height - 2 * margin) / rows))
    node_w = Emu(int(cell_w * 0.8))
    node_h = Emu(int(cell_h * 0.6))

    positions: dict[str, tuple[int, int, int, int]] = {}
    for i, node in enumerate(nodes):
        r, c = divmod(i, cols)
        cx = left + margin + int(c * cell_w) + int((cell_w - node_w) / 2)
        cy = top + margin + int(r * cell_h) + int((cell_h - node_h) / 2)
        positions[node.id] = (cx, cy, int(node_w), int(node_h))
        shape = slide.shapes.add_shape(
            SHAPE_MAP.get(node.shape, MSO_SHAPE.ROUNDED_RECTANGLE),
            Emu(cx), Emu(cy), Emu(int(node_w)), Emu(int(node_h)),
        )
        shape.text_frame.text = node.label
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(11)

    by_id: dict[str, DiagramNode] = {n.id: n for n in nodes}
    for edge in diagram.edges:
        if edge.source not in positions or edge.target not in positions:
            continue
        x1, y1, w1, h1 = positions[edge.source]
        x2, y2, w2, h2 = positions[edge.target]
        start_x, start_y = x1 + w1 // 2, y1 + h1
        end_x, end_y = x2 + w2 // 2, y2
        connector = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Emu(start_x), Emu(start_y), Emu(end_x), Emu(end_y)
        )
        _add_arrow(connector)
        if edge.label:
            label = slide.shapes.add_textbox(
                Emu((start_x + end_x) // 2 - Emu(300000)),
                Emu((start_y + end_y) // 2 - Emu(150000)),
                Emu(600000),
                Emu(300000),
            )
            label.text_frame.text = edge.label
            for paragraph in label.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)

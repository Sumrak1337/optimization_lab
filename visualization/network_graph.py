import math
import dash_cytoscape as cyto


NODE_COLORS = {
    "supplier": "#0ea5e9",
    "manufacturer": "#8b5cf6",
    "warehouse": "#10b981",
    "customer": "#f59e0b",
}



def create_graph_elements(network):
    """
    Преобразует Network в формат элементов Cytoscape.
    Сохраняет ранее заданные координаты узлов.
    """

    elements = []

    node_count = len(network.nodes)

    for index, node in enumerate(network.nodes.values()):
        # TODO: add another node type checking
        # color = NODE_COLORS.get(node.node_type, "#64748b")
        color = "#64748b"

        # Если координаты уже сохранены, используем их.
        # Иначе размещаем узлы по окружности.
        position = node.position or {}

        if (
            isinstance(position.get("x"), (int, float))
            and isinstance(position.get("y"), (int, float))
        ):
            x = position["x"]
            y = position["y"]
        else:
            angle = 2 * math.pi * index / max(node_count, 1)
            radius = max(180, node_count * 35)

            x = radius * math.cos(angle)
            y = radius * math.sin(angle)

        elements.append(
            {
                "data": {
                    "id": node.id,
                    "label": node.name,
                    "color": color,
                },
                "position": {
                    "x": x,
                    "y": y,
                },
            }
        )

    for edge in network.edges.values():
        if not edge.enabled:
            continue

        elements.append(
            {
                "data": {
                    "id": edge.id,
                    "source": edge.source_node_id,
                    "target": edge.target_node_id,
                }
            }
        )

    return elements



def create_network_graph(graph_id="network-graph"):
    """
    Создаёт компонент интерактивного графа.
    """

    return cyto.Cytoscape(
        id=graph_id,
        elements=[],
        layout={
            "name": "preset",
            "animate": True,
            "nodeRepulsion": 4500,
            "idealEdgeLength": 120,
            "fit": True,
            "padding": 50,
        },
        stylesheet=[
            {
                "selector": "node",
                "style": {
                    "label": "data(label)",
                    "background-color": "data(color)",
                    "color": "#f8fafc",
                    "font-size": "12px",
                    "font-weight": "bold",
                    "text-valign": "center",
                    "text-halign": "center",
                    "width": "100px",
                    "height": "60px",
                    "shape": "round-rectangle",
                    "border-width": 1,
                    "border-color": "#cbd5e1",
                    "text-wrap": "wrap",
                    "text-max-width": "90px",
                },
            },
            {
                "selector": "edge",
                "style": {
                    "width": 2,
                    "line-color": "#64748b",
                    "target-arrow-color": "#38bdf8",
                    "target-arrow-shape": "triangle",
                    "curve-style": "bezier",
                    "arrow-scale": 1.2,
                },
            },
        ],
        style={
            "width": "100%",
            "height": "550px",
            "backgroundColor": "#0f172a",
        },
        minZoom=0.3,
        maxZoom=2.5,
        userZoomingEnabled=True,
        userPanningEnabled=True,
        boxSelectionEnabled=False,
    )

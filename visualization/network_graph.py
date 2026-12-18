import dash_cytoscape as cyto

BASE_STYLE = [
    {"selector": "node", "style": {
        "label": "data(label)", "background-color": "#1e293b", "color": "#f8fafc",
        "font-size": "12px", "font-weight": "bold", "text-valign": "center", "text-halign": "center",
        "width": "100px", "height": "60px", "shape": "round-rectangle",
        "border-width": 1, "border-color": "#38bdf8", "text-wrap": "wrap", "text-max-width": "90px"}},
    {"selector": "edge", "style": {
        "width": 2, "line-color": "#64748b", "target-arrow-color": "#38bdf8",
        "target-arrow-shape": "triangle", "curve-style": "bezier", "arrow-scale": 1.2}},
]


def make_graph(graph_id):
    return cyto.Cytoscape(
        id=graph_id,
        elements=[],
        layout={"name": "preset"},
        stylesheet=BASE_STYLE,
        style={"width": "100%", "height": "550px", "backgroundColor": "#0f172a"},
        minZoom=0.3, maxZoom=2.5,
        userZoomingEnabled=True, userPanningEnabled=True, boxSelectionEnabled=False,
    )


def highlight_style(selected_id=None):
    style = list(BASE_STYLE)
    if selected_id:
        style.append({"selector": f"#{selected_id}", "style": {
            "border-width": 3, "border-color": "#f59e0b",
            "line-color": "#f59e0b", "target-arrow-color": "#f59e0b"}})
    return style

from dash import html, dcc
from visualization.network_graph import make_graph


def create_network_designer():
    return html.Div(
        id="network-page",
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(className="page-heading", children=[
                html.H1("Network Designer", className="page-title"),
                html.P("Build the skeleton: nodes and edges.", className="page-description"),
            ]),
            html.Div(className="network-workspace", children=[
                html.Div(className="network-canvas", children=[
                    html.Div(className="content-card", children=[
                        html.H3("Network graph"),
                        make_graph("nd-graph"),
                    ]),
                ]),
                html.Div(className="network-controls", children=[
                    html.Div(className="content-card", children=[
                        html.H3("Add node"),
                        dcc.Input(id="nd-node-name", type="text", placeholder="Node name",
                                  className="text-input", debounce=True),
                        html.Button("Add node", id="nd-add-node", n_clicks=0, className="primary-button"),
                    ]),
                    html.Div(className="content-card", children=[
                        html.H3("Add edge"),
                        dcc.Dropdown(id="nd-edge-source", options=[], placeholder="From"),
                        dcc.Dropdown(id="nd-edge-target", options=[], placeholder="To"),
                        html.Button("Add edge", id="nd-add-edge", n_clicks=0, className="primary-button"),
                    ]),
                    html.Div(id="nd-status", className="status-message"),
                    html.Div(className="content-card", children=[
                        html.H3("Nodes"), html.Div(id="nd-nodes-list"),
                    ]),
                    html.Div(className="content-card", children=[
                        html.H3("Edges"), html.Div(id="nd-edges-list"),
                    ]),
                ]),
            ]),
        ],
    )
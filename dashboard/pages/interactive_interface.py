from dash import html, dcc
from visualization.network_graph import create_network_graph


def create_interface_page():
    return html.Div(
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(
                className="page-heading",
                children=[
                    html.H1("Interactive Interface", className="page-title"),
                    html.P(
                        "Click a node or an edge to inspect and tune its activities. "
                        "Every change is saved instantly and mirrored to the model input.",
                        className="page-description",
                    ),
                ],
            ),
            dcc.Store(id="interface-selected", data=None),
            dcc.Store(id="interface-version", data=0),

            html.Div(
                className="period-bar",
                children=[
                    html.Label("Active period", htmlFor="interface-period"),
                    dcc.Dropdown(
                        id="interface-period",
                        options=[],
                        placeholder="Select a period",
                        clearable=False,
                        className="period-select",
                    ),
                    html.Div(id="model-input-summary", className="model-input-summary"),
                ],
            ),

            html.Div(
                className="interface-workspace",
                children=[
                    html.Div(
                        className="content-card interface-canvas",
                        children=[
                            html.H3("Network"),
                            create_network_graph(graph_id="interface-graph"),
                        ],
                    ),
                    html.Div(
                        className="interface-sidebar",
                        children=[
                            html.Div(id="interface-sel-header", className="interface-sel-header",
                                     children="Select a node or an edge."),
                            html.Div(id="interface-cards", className="interface-cards"),
                            html.Button(
                                "Add activity",
                                id="interface-add-activity",
                                n_clicks=0,
                                className="primary-button",
                                style={"display": "none"},
                            ),
                            html.Div(
                                id="interface-create-card",
                                className="activity-card create-card",
                                style={"display": "none"},
                                children=[
                                    html.H4("New activity"),
                                    dcc.RadioItems(
                                        id="interface-act-type",
                                        options=[
                                            {"label": "Supply", "value": "supply"},
                                            {"label": "Demand", "value": "demand"},
                                        ],
                                        value="supply",
                                        inline=True,
                                    ),
                                    html.Label("Product"),
                                    dcc.Dropdown(id="interface-product", options=[], placeholder="Select product"),
                                    html.Label("Period"),
                                    dcc.Dropdown(id="interface-act-period", options=[], placeholder="Select period", clearable=False),
                                    html.Label("Volume range"),
                                    dcc.RangeSlider(id="interface-range", min=0, max=100, step=1, value=[0, 100],
                                                    allowCross=False, tooltip={"placement": "bottom", "always_visible": True}),
                                    html.Label("Cost / Price"),
                                    dcc.Input(id="interface-money", type="number", min=0, value=0, className="text-input", debounce=True),
                                    html.Div(
                                        className="create-actions",
                                        children=[
                                            html.Button("Save", id="interface-save-activity", n_clicks=0, className="primary-button"),
                                            html.Button("Cancel", id="interface-cancel-activity", n_clicks=0, className="secondary-button"),
                                        ],
                                    ),
                                ],
                            ),
                            html.Div(id="interface-status", className="status-message"),
                        ],
                    ),
                ],
            ),
        ],
    )

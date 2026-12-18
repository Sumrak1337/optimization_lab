from dash import html, dcc
from visualization.network_graph import make_graph


def create_interface_page():
    return html.Div(
        id="interface-page",
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(className="page-heading", children=[
                html.H1("Interactive Interface", className="page-title"),
                html.P("Click a node or edge to tune its activities. Changes save instantly.",
                       className="page-description"),
            ]),
            html.Div(className="period-bar", children=[
                html.Label("Active period"),
                dcc.Dropdown(id="if-period", options=[], placeholder="Select period",
                             clearable=False, className="period-select"),
                html.Div(id="if-summary", className="model-input-summary"),
            ]),
            html.Div(className="interface-workspace", children=[
                html.Div(className="content-card interface-canvas", children=[
                    html.H3("Network"), make_graph("if-graph"),
                ]),
                html.Div(className="interface-sidebar", children=[
                    html.Div(id="if-header", className="interface-sel-header",
                             children="Select a node or an edge."),
                    html.Div(id="if-cards", className="interface-cards"),
                    html.Button("Add activity", id="if-add-activity", n_clicks=0,
                                className="primary-button", style={"display": "none"}),
                    html.Div(id="if-create-card", className="activity-card create-card",
                             style={"display": "none"}, children=[
                        html.H4("New activity"),
                        dcc.RadioItems(id="if-act-type",
                                       options=[{"label": "Supply", "value": "supply"},
                                                {"label": "Demand", "value": "demand"}],
                                       value="supply", inline=True),
                        html.Label("Product"),
                        dcc.Dropdown(id="if-product", options=[], placeholder="Select product"),
                        html.Label("Period"),
                        dcc.Dropdown(id="if-act-period", options=[], placeholder="Select period", clearable=False),
                        html.Label("Volume range"),
                        dcc.RangeSlider(id="if-range", min=0, max=100, step=1, value=[0, 100],
                                        allowCross=False, tooltip={"placement": "bottom", "always_visible": True}),
                        html.Label("Cost / Price"),
                        dcc.Input(id="if-money", type="number", min=0, value=0, className="text-input", debounce=True),
                        html.Div(className="create-actions", children=[
                            html.Button("Save", id="if-save-activity", n_clicks=0, className="primary-button"),
                            html.Button("Cancel", id="if-cancel-activity", n_clicks=0, className="secondary-button"),
                        ]),
                    ]),
                    html.Div(id="if-status", className="status-message"),
                ]),
            ]),
        ],
    )

from dash import html, dcc
from core.network import storage


def create_scenarios():
    options = storage.list_bundles(storage.DEFAULT_DIR)
    return html.Div(
        id="scenarios-page",
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(className="page-heading", children=[
                html.H1("Scenarios", className="page-title"),
                html.P("Create, save and open networks.", className="page-description"),
            ]),
            html.Div(id="sc-status", className="status-message"),
            html.Div(className="data-grid", children=[
                html.Div(className="content-card", children=[
                    html.H3("New network"),
                    dcc.Input(id="sc-name", type="text", placeholder="Network name",
                              className="text-input", debounce=True),
                    html.Button("Create", id="sc-create", n_clicks=0, className="primary-button"),
                    html.Button("Save current", id="sc-save", n_clicks=0, className="secondary-button"),
                ]),
                html.Div(className="content-card", children=[
                    html.H3("Open saved"),
                    dcc.Dropdown(id="sc-open-select", options=options, placeholder="Select a network"),
                    html.Button("Open", id="sc-open", n_clicks=0, className="primary-button"),
                    html.Div(id="sc-current", className="status-message", children="Current network"),
                ]),
            ]),
        ],
    )
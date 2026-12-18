from dash import html


def create_overview():
    return html.Div(
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(className="page-heading", children=[
                html.H1("Overview", className="page-title"),
                html.P("Design the network, define data, tune activities interactively.",
                       className="page-description"),
            ]),
            html.Div(id="overview-stats", className="stats-grid"),
        ],
    )
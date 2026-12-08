from dash import html


def create_placeholder(title: str, description: str):
    return html.Div([
        html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
        html.H1(title, className="page-title"),
        html.P(description, className="page-description"),
        html.Div([
            html.Div("This section is under development.",
                     className="empty-state"),
        ], className="content-card"),
    ], className="page-content")

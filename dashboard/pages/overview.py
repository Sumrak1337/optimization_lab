from dash import html


def create_stat_card(title: str, value: str, description: str):
    return html.Div([
        html.Div(title, className="stat-title"),
        html.Div(value, className="stat-value"),
        html.Div(description, className="stat-description"),
    ], className="stat-card")


def create_overview():
    return html.Div([
        html.Div([
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.H1("Network Overview", className="page-title"),
            html.P(
                "Design, simulate and optimize your economic network.",
                className="page-description",
            ),
        ], className="page-heading"),

        html.Div([
            create_stat_card(
                "NETWORK NODES", "00", "Defined network entities"
            ),
            create_stat_card(
                "CONNECTIONS", "00", "Logistics relationships"
            ),
            create_stat_card(
                "PRODUCTS", "00", "Products in the network"
            ),
            create_stat_card(
                "OPTIMIZATION STATUS", "IDLE",
                "Waiting for initialization"
            ),
        ], className="stats-grid"),

        html.Div([
            html.Div([
                html.Div("Network Topology", className="card-title"),
                html.Div(
                    "No network has been created yet",
                    className="empty-state",
                ),
            ], className="content-card network-preview"),
        ], className="content-grid"),
    ], className="page-content")

from dash import html, dcc
from dash_iconify import DashIconify


def _nav(label, icon, href, item_id):
    return dcc.Link(
        [DashIconify(icon=f"lucide:{icon}", width=19, className="nav-icon"),
         html.Span(label, className="nav-label")],
        href=href, id=item_id, className="nav-item",
    )


def create_layout():
    return html.Div(
        className="app-container",
        children=[
            dcc.Location(id="url", refresh=False),
            dcc.Store(id="network-store", storage_type="session",
                      data={"name": "Untitled Network", "nodes": [], "edges": []}),
            dcc.Store(id="sets-store", storage_type="session", data={"products": [], "periods": []}),
            dcc.Store(id="activities-store", storage_type="session",
                      data={"supply": [], "demand": [], "transport": []}),

            html.Aside(
                className="sidebar",
                children=[
                    html.Div([
                        html.Div("OL", className="brand-icon"),
                        html.Div([
                            html.Div("OPTIMIZATION LAB", className="brand-title"),
                            html.Div("SUPPLY CHAIN INTELLIGENCE", className="brand-subtitle"),
                        ], className="brand-text"),
                    ], className="brand-container"),
                    html.Div("WORKSPACE", className="nav-section-title"),
                    html.Nav([
                        _nav("Overview", "layout-dashboard", "/", "nav-overview"),
                        _nav("Network Designer", "network", "/network", "nav-network"),
                        _nav("Data", "database", "/data", "nav-data"),
                        _nav("Interactive Interface", "mouse-pointer-click", "/interface", "nav-interface"),
                        _nav("Scenarios", "sliders", "/scenarios", "nav-scenarios"),
                    ], className="navigation"),
                    html.Div(className="sidebar-spacer"),
                ],
            ),

            html.Div([
                html.Header([
                    html.Div([
                        html.Span("WORKSPACE", className="breadcrumb-muted"),
                        html.Span("/", className="breadcrumb-divider"),
                        html.Span("Overview", id="breadcrumb-current", className="breadcrumb-current"),
                    ], className="breadcrumbs"),
                    html.Div([
                        html.Div("DEMO ENVIRONMENT", className="environment-badge"),
                        html.Div("OL", className="user-avatar"),
                    ], className="topbar-actions"),
                ], className="topbar"),
                html.Main(id="page-content", className="main-container"),
            ], className="workspace"),
        ],
    )
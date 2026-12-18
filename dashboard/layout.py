from dash import html, dcc
from dash_iconify import DashIconify


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

def create_sidebar():
    return html.Aside(
        [
            html.Div(
                [
                    html.Div(
                        "OL",
                        className="brand-icon",
                    ),

                    html.Div(
                        [
                            html.Div(
                                "OPTIMIZATION LAB",
                                className="brand-title",
                            ),
                            html.Div(
                                "SUPPLY CHAIN INTELLIGENCE",
                                className="brand-subtitle",
                            ),
                        ],
                        className="brand-text",
                    ),
                ],
                className="brand-container",
            ),

            html.Div(
                "WORKSPACE",
                className="nav-section-title",
            ),

            html.Nav(
                [

                    create_nav_item(
                        "Overview",
                        "layout-dashboard",
                        "/",
                        "nav-overview",
                        active=True,
                    ),

                    create_nav_item(
                        "Network Designer",
                        "network",
                        "/network",
                        "nav-network",
                    ),

                    create_nav_item(
                        "Data",
                        "database",
                        "/data",
                        "nav-data",
                    ),

                    create_nav_item(
                        "Interactive Interface",
                        "mouse-pointer-click",
                        "/interface",
                        "nav-interface",
                    ),

                    create_nav_item(
                        "Scenarios",
                        "sliders",
                        "/scenarios",
                        "nav-scenarios",
                    ),

                    create_nav_item(
                        "Optimization Lab",
                        "cpu",
                        "/optimization",
                        "nav-optimization",
                    ),

                    create_nav_item(
                        "Analytics",
                        "chart-bar",
                        "/analytics",
                        "nav-analytics",
                    ),

                ],
                className="navigation",
            ),

            html.Div(
                className="sidebar-spacer",
            ),

            html.Div(
                "SYSTEM",
                className="nav-section-title",
            ),

            create_nav_item(
                "Settings",
                "settings",
                "/settings",
                "nav-settings",  # TODO: ?
            ),

            html.Div(
                [
                    html.Div(
                        "OPTIMIZATION ENGINE",
                        className="system-label",
                    ),
                    html.Div(
                        [
                            html.Span(
                                className="status-dot",
                            ),
                            "Ready to initialize",
                        ],
                        className="system-status",
                    ),
                ],
                className="system-card",
            ),

        ],
        className="sidebar",
    )


# --------------------------------------------------
# Navigation item
# --------------------------------------------------

def create_nav_item(
    label: str,
    icon: str,
    href: str,
    item_id: str,
    active: bool = False,
):
    classes = "nav-item"
    if active:
        classes += " active"

    return dcc.Link(
        [
            DashIconify(
                icon=f"lucide:{icon}",
                width=19,
                className="nav-icon",
            ),
            html.Span(
                label,
                className="nav-label",
            ),
        ],
        href=href,
        id=item_id,
        className=classes,
    )


# --------------------------------------------------
# Topbar
# --------------------------------------------------

def create_topbar():

    return html.Header(
        [

            html.Div(
                [
                    html.Span(
                        "WORKSPACE",
                        className="breadcrumb-muted",
                    ),
                    html.Span(
                        "/",
                        className="breadcrumb-divider",
                    ),
                    html.Span(
                        "Overview",
                        id="breadcrumb-current",
                        className="breadcrumb-current",
                    ),
                ],
                className="breadcrumbs",
            ),

            html.Div(
                [
                    html.Div(
                        "DEMO ENVIRONMENT",
                        className="environment-badge",
                    ),
                    html.Div(
                        "OL",
                        className="user-avatar",
                    ),
                ],
                className="topbar-actions",
            ),

        ],
        className="topbar",
    )


# --------------------------------------------------
# Overview page placeholder
# --------------------------------------------------

def create_overview():

    return html.Div(
        [

            html.Div(
                [
                    html.Div(
                        "SUPPLY CHAIN INTELLIGENCE",
                        className="eyebrow",
                    ),

                    html.H1(
                        "Network Overview",
                        className="page-title",
                    ),

                    html.P(
                        "Design, simulate and optimize "
                        "your economic network.",
                        className="page-description",
                    ),
                ],
                className="page-heading",
            ),

            html.Div(
                [

                    create_stat_card(
                        "NETWORK NODES",
                        "00",
                        "Defined network entities",
                    ),

                    create_stat_card(
                        "CONNECTIONS",
                        "00",
                        "Logistics relationships",
                    ),

                    create_stat_card(
                        "PRODUCTS",
                        "00",
                        "Products in the network",
                    ),

                    create_stat_card(
                        "OPTIMIZATION STATUS",
                        "IDLE",
                        "Waiting for initialization",
                    ),

                ],
                className="stats-grid",
            ),

            html.Div(
                [

                    html.Div(
                        [
                            html.Div(
                                "Network Topology",
                                className="card-title",
                            ),

                            html.Div(
                                "No network has been created yet",
                                className="empty-state",
                            ),
                        ],
                        className="content-card network-preview",
                    ),

                ],
                className="content-grid",
            ),

        ],
        className="page-content",
    )


# --------------------------------------------------
# Statistics card
# --------------------------------------------------

def create_stat_card(
    title: str,
    value: str,
    description: str,
):

    return html.Div(
        [

            html.Div(
                title,
                className="stat-title",
            ),

            html.Div(
                value,
                className="stat-value",
            ),

            html.Div(
                description,
                className="stat-description",
            ),

        ],
        className="stat-card",
    )


# --------------------------------------------------
# Main layout
# --------------------------------------------------

def create_layout():

    return html.Div(
        [
            dcc.Location(id="url", refresh=False),
            dcc.Store(
                id="ui-state",
                storage_type="session",
                data={},
            ),
            # Текущая сеть должна быть доступна между страницами.
            dcc.Store(
                id="current-network",
                storage_type="session",
            ),

            dcc.Store(
                id="model-input",
                storage_type="session",
                data={"supply": [], "demand": [], "transport": []},
            ),

            create_sidebar(),

            html.Div(
                [
                    create_topbar(),
                    html.Main(
                        # create_overview(),
                        id="page-content",
                        className="main-container",
                    ),

                ],
                className="workspace",
            ),

        ],
        className="app-container",
    )

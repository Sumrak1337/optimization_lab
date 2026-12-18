from dash import Input, Output, html

from dashboard.pages import PAGES


def register_navigation_callbacks(app):
    @app.callback(
        Output("page-content", "children"),
        Output("breadcrumb-current", "children"),
        Output("nav-overview", "className"),
        Output("nav-network", "className"),
        Output("nav-data", "className"),
        Output("nav-interface", "className"),
        Output("nav-scenarios", "className"),
        Output("nav-optimization", "className"),
        Output("nav-analytics", "className"),
        Output("nav-settings", "className"),
        Input("url", "pathname"),
    )
    def display_page(pathname):
        page = PAGES.get(pathname)

        if page is None:
            page_title = "Page Not Found"
            page_content = html.Div([
                html.H1(page_title, className="page-title"),
                html.P(
                    "The requested page does not exist.",
                    className="page-description",
                ),
            ], className="page-content")
        else:
            page_title = page["title"]
            page_content = page["layout"]()

        nav_classes = {
            "/": "nav-item active" if pathname == "/" else "nav-item",
            "/network": "nav-item active" if pathname == "/network" else "nav-item",
            "/data": "nav-item active" if pathname == "/data" else "nav-item",
            "/interface": "nav-item active" if pathname == "/interface" else "nav-item",
            "/scenarios": "nav-item active" if pathname == "/scenarios" else "nav-item",
            "/optimization": "nav-item active" if pathname == "/optimization" else "nav-item",
            "/analytics": "nav-item active" if pathname == "/analytics" else "nav-item",
            "/settings": "nav-item active" if pathname == "/settings" else "nav-item",
        }

        return (
            page_content,
            page_title,
            nav_classes["/"],
            nav_classes["/network"],
            nav_classes["/data"],
            nav_classes["/interface"],
            nav_classes["/scenarios"],
            nav_classes["/optimization"],
            nav_classes["/analytics"],
            nav_classes["/settings"],
        )

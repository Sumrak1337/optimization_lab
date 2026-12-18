from dash import html, dcc


def _card(title, name_id, add_id, list_id, placeholder):
    return html.Div(className="content-card", children=[
        html.H3(title),
        dcc.Input(id=name_id, type="text", placeholder=placeholder, className="text-input", debounce=True),
        html.Button("Add", id=add_id, n_clicks=0, className="primary-button"),
        html.Div(id=list_id),
    ])


def create_data_page():
    return html.Div(
        id="data-page",
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(className="page-heading", children=[
                html.H1("Data", className="page-title"),
                html.P("Products and planning periods.", className="page-description"),
            ]),
            html.Div(id="data-status", className="status-message"),
            html.Div(className="data-grid", children=[
                _card("Products", "data-product-name", "data-add-product", "data-products-list", "e.g. Wheat"),
                _card("Periods", "data-period-name", "data-add-period", "data-periods-list", "e.g. January 2027"),
            ]),
        ],
    )

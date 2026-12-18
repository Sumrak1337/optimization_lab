from dash import html, dcc


def _entity_card(title, name_id, add_id, status_id, list_id, placeholder):
    return html.Div(
        className="content-card",
        children=[
            html.H3(title),
            html.Label("Name"),
            dcc.Input(
                id=name_id,
                type="text",
                placeholder=placeholder,
                className="text-input",
                debounce=True,
            ),
            html.Button("Add", id=add_id, n_clicks=0, className="primary-button"),
            html.Div(id=status_id, className="status-message"),
            html.H4("Existing"),
            html.Div(id=list_id, children="Nothing here yet."),
        ],
    )


def create_data_page():
    return html.Div(
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(
                className="page-heading",
                children=[
                    html.H1("Data", className="page-title"),
                    html.P(
                        "Manage the products and planning periods used across the network.",
                        className="page-description",
                    ),
                ],
            ),
            dcc.Store(id="data-version", data=0),
            dcc.Store(id="pending-product-delete", data=None),
            dcc.Store(id="pending-period-delete", data=None),
            dcc.ConfirmDialog(id="product-delete-confirm"),
            dcc.ConfirmDialog(id="period-delete-confirm"),
            html.Div(
                className="data-grid",
                children=[
                    _entity_card(
                        "Products",
                        "data-product-name",
                        "data-add-product",
                        "data-product-status",
                        "data-products-list",
                        "e.g. Wheat",
                    ),
                    _entity_card(
                        "Periods",
                        "data-period-name",
                        "data-add-period",
                        "data-period-status",
                        "data-periods-list",
                        "e.g. January 2027",
                    ),
                ],
            ),
        ],
    )

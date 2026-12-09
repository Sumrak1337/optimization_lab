from dash import html, dcc

def create_scenarios():
    return html.Div([
        html.Div([
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.H1("Scenarios", className="page-title"),
            html.P(
                "Create, compare and manage optimization scenarios.",
                className="page-description",
            ),
            html.Div([
                # Сохранённые сети
                html.Div(
                    className="content-card",
                    children=[
                        html.H3("Мои сети"),
                        dcc.Dropdown(
                            id="saved-network-selector",
                            options=[],
                            placeholder="Выберите сохранённую сеть",
                            clearable=False,
                        ),

                        html.Div(
                            id="saved-network-info",
                            className="status-message",
                        ),

                        html.Div(
                            style={
                                "display": "flex",
                                "gap": "10px",
                                "marginTop": "16px",
                            },
                            children=[
                                html.Button(
                                    "Обновить список",
                                    id="refresh-saved-networks-button",
                                    n_clicks=0,
                                    className="secondary-button",
                                ),

                                html.Button(
                                    "Открыть сеть",
                                    id="open-saved-network-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),
                            ],
                        ),

                        html.Div(
                            id="saved-network-status",
                            className="status-message",
                        ),

                        # Создание сети
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Новая сеть"),
                                html.Label("Название сети",
                                           htmlFor="network-name"),
                                dcc.Input(
                                    id="network-name",
                                    type="text",
                                    placeholder="Например, Logistics Network",
                                    className="text-input",
                                    debounce=True,
                                ),
                                html.Button(
                                    "Создать сеть",
                                    id="create-network-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),
                                html.Div(
                                    id="network-creation-status",
                                    className="status-message",
                                ),
                                dcc.Store(
                                    id="current-network",
                                    storage_type="session",
                                ),
                            ],
                        ),

                        # Информация о созданной сети
                        html.Div(
                            id="created-network-details",
                            className="content-card",
                        ),
                    ],
                ),

            ], className="stats-grid"),
        ], className="page-scenario"),
    ],
    )

from dash import html, dcc


def create_scenarios():
    return html.Div(
        className="page-content page-scenario",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.H1("Scenarios", className="page-title"),
            html.P(
                "Создавайте и управляйте логистическими сетями, "
                "которые станут основой сценариев оптимизации.",
                className="page-description",
            ),

            html.Div(
                className="scenario-network-grid",
                children=[
                    # Сохранённые сети
                    html.Div(
                        className="content-card",
                        children=[
                            html.H3("Сохранённые сети"),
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
                                className="scenario-actions",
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
                        ],
                    ),

                    # Создание сети
                    html.Div(
                        className="content-card",
                        children=[
                            html.H3("Создание сети"),
                            html.Label("Название сети", htmlFor="network-name"),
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
                        ],
                    ),

                    # Информация о текущей сети
                    html.Div(
                        id="created-network-details",
                        className="content-card scenario-network-details",
                        children=[
                            html.H3("Текущая сеть"),
                            html.P(
                                "Создайте новую сеть или откройте одну "
                                "из сохранённых.",
                                className="empty-state-text",
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

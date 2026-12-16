from dash import html, dcc

from visualization.network_graph import create_network_graph
from dashboard.pages.activities_panel import create_activities_panel


def create_network_designer():
    return html.Div(
        className="page-content",
        children=[
            html.Div("SUPPLY CHAIN INTELLIGENCE", className="eyebrow"),
            html.Div(
                className="page-heading",
                children=[
                    html.H1("Network Designer", className="page-title"),
                    html.P("Создайте экономико-логистическую сеть для дальнейшего моделирования.", className="page-description"),
                ],
            ),

            # Рабочая область: граф слева, панели управления справа
            html.Div(
                className="network-workspace",
                children=[
                    html.Div(
                        className="network-canvas",
                        children=[
                        # Визуализация сети
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Граф сети"),
                                html.P(
                                    "Перемещайте узлы мышью, "
                                    "используйте масштабирование для изучения сети."
                                ),
                                create_network_graph(),
                                html.Div(
                                    id="position-save-status",
                                    style={"display": "none"},
                                ),
                            ],
                        ),
                        ],
                    ),
                    html.Div(
                        className="network-controls",
                        children=[
                        # Панель редактирования узла
                        dcc.Store(id="selected-node"),

                        html.Div(
                            id="node-editor-panel",
                            className="content-card",
                            style={"display": "none"},
                            children=[
                                html.H3("Свойства узла"),

                                html.Label("Название узла"),
                                dcc.Input(
                                    id="edit-node-name",
                                    type="text",
                                    className="text-input",
                                ),

                                html.Button(
                                    "Сохранить изменения",
                                    id="save-node-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),

                                html.Button(
                                    "Удалить узел",
                                    id="delete-node-button",
                                    n_clicks=0,
                                    className="danger-button",
                                ),

                                html.Div(
                                    id="node-delete-status",
                                    className="status-message",
                                ),

                                html.Div(
                                    id="node-edit-status",
                                    className="status-message",
                                ),
                            ],
                        ),

                        # Хранение выбранной связи
                        dcc.Store(id="selected-edge"),

                        # Панель редактирования связи
                        html.Div(
                            id="edge-editor-panel",
                            className="content-card",
                            style={"display": "none"},
                            children=[
                                html.H3("Свойства связи"),

                                html.Label("Начальный узел"),
                                dcc.Dropdown(
                                    id="edit-edge-source",
                                    options=[],
                                    clearable=False,
                                ),

                                html.Label("Конечный узел"),
                                dcc.Dropdown(
                                    id="edit-edge-target",
                                    options=[],
                                    clearable=False,
                                ),

                                html.Button(
                                    "Сохранить изменения",
                                    id="save-edge-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),
                                html.Button(
                                    "Удалить связь",
                                    id="delete-edge-button",
                                    n_clicks=0,
                                    className="danger-button",
                                ),

                                html.Div(
                                    id="edge-delete-status",
                                    className="status-message",
                                ),

                                html.Div(
                                    id="edge-edit-status",
                                    className="status-message",
                                ),
                            ],
                        ),

                        # Создание узлов
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Добавить узел"),

                                html.Label("Название узла", htmlFor="node-name"),
                                dcc.Input(
                                    id="node-name",
                                    type="text",
                                    placeholder="Например, Центральный склад",
                                    className="text-input",
                                ),

                                html.Button(
                                    "Добавить узел",
                                    id="add-node-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),

                                html.Div(
                                    id="node-creation-status",
                                    className="status-message",
                                ),
                            ],
                        ),

                        # Список узлов
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Узлы сети"),
                                html.Div(
                                    id="nodes-list",
                                    children="Пока узлов нет.",
                                ),
                            ],
                        ),

                        # Создание связей
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Добавить связь"),

                                html.Label("Начальный узел", htmlFor="edge-source"),
                                dcc.Dropdown(
                                    id="edge-source",
                                    options=[],
                                    placeholder="Выберите начальный узел",
                                    clearable=False,
                                ),

                                html.Label(
                                    "Конечный узел",
                                    htmlFor="edge-target",
                                ),
                                dcc.Dropdown(
                                    id="edge-target",
                                    options=[],
                                    placeholder="Выберите конечный узел",
                                    clearable=False,
                                ),

                                html.Button(
                                    "Добавить связь",
                                    id="add-edge-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),

                                html.Div(
                                    id="edge-creation-status",
                                    className="status-message",
                                ),
                            ],
                        ),

                        # Список связей
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Связи сети"),
                                html.Div(
                                    id="edges-list",
                                    children="Пока связей нет.",
                                ),
                            ],
                        ),

                        # Периоды планирования
                        html.Div(
                            className="content-card",
                            children=[
                                html.H3("Периоды планирования"),

                                html.Label("Название периода",
                                           htmlFor="period-name"),
                                dcc.Input(
                                    id="period-name",
                                    type="text",
                                    placeholder="Например, Январь 2027",
                                    className="text-input",
                                    debounce=True,
                                ),

                                html.Button(
                                    "Добавить период",
                                    id="add-period-button",
                                    n_clicks=0,
                                    className="primary-button",
                                ),

                                html.Div(
                                    id="period-status",
                                    className="status-message",
                                ),

                                html.H4("Периоды сети"),
                                html.Div(
                                    id="periods-list",
                                    children="Пока периодов нет.",
                                ),
                            ],
                        ),

                        create_activities_panel(),
                        ],
                    ),
                ],
            ),
        ],
    )

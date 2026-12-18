
from dash import dcc, html


def create_activities_panel():
    return html.Div(
        className="activities-panel",
        children=[
            # Каталог продуктов
            html.Div(
                className="content-card",
                children=[
                    html.H3("Каталог продуктов"),

                    html.Label("Название продукта"),
                    dcc.Input(
                        id="product-name",
                        type="text",
                        placeholder="Например, Пшеница",
                        className="text-input",
                    ),

                    html.Label("Единица измерения"),
                    dcc.Input(
                        id="product-unit",
                        type="text",
                        value="тонна",
                        placeholder="Например, тонна",
                        className="text-input",
                    ),

                    html.Button(
                        "Добавить продукт",
                        id="add-product-button",
                        n_clicks=0,
                        className="primary-button",
                    ),

                    html.Div(
                        id="product-status",
                        className="status-message",
                    ),

                    html.H4("Доступные продукты"),

                    html.Div(
                        id="products-list",
                        children="Пока продуктов нет.",
                    ),
                ],
            ),

            html.Div(
                className="section-heading",
                children=[
                    html.H3("Управление активностями"),
                    html.P(
                        "Настройте производство, спрос и транспортировку."
                    ),
                ],
            ),

            dcc.Tabs(
                id="activity-tabs",
                value="supply",
                children=[
                    # SUPPLY
                    dcc.Tab(
                        label="Supply",
                        value="supply",
                        children=[
                            html.Div(
                                className="activity-form",
                                children=[
                                    html.Label("Продукт"),
                                    dcc.Dropdown(
                                        id="supply-product",
                                        options=[],
                                        placeholder="Выберите продукт",
                                    ),

                                    html.Label("Узел"),
                                    dcc.Dropdown(
                                        id="supply-node",
                                        options=[],
                                        placeholder="Выберите узел",
                                    ),

                                    html.Label("Период"),
                                    dcc.Dropdown(
                                        id="supply-period",
                                        options=[],
                                        placeholder="Без периода (базовый)",
                                        clearable=True,
                                    ),

                                    html.Label("Диапазон объёма"),
                                    dcc.RangeSlider(
                                        id="supply-range",
                                        min=0,
                                        max=100,
                                        step=1,
                                        value=[0, 100],
                                        allowCross=False,
                                        tooltip={
                                            "placement": "bottom",
                                            "always_visible": True,
                                        },
                                    ),

                                    html.Label("Стоимость производства"),
                                    dcc.Input(
                                        id="supply-cost",
                                        type="number",
                                        min=0,
                                        value=0,
                                        placeholder="Стоимость",
                                    ),

                                    html.Button(
                                        "Добавить Supply",
                                        id="add-supply-button",
                                        n_clicks=0,
                                    ),

                                    html.Div(
                                        id="supply-status",
                                        className="activity-status",
                                    ),
                                ],
                            ),
                        ],
                    ),

                    # DEMAND
                    dcc.Tab(
                        label="Demand",
                        value="demand",
                        children=[
                            html.Div(
                                className="activity-form",
                                children=[
                                    html.Label("Продукт"),
                                    dcc.Dropdown(
                                        id="demand-product",
                                        options=[],
                                        placeholder="Выберите продукт",
                                    ),

                                    html.Label("Узел"),
                                    dcc.Dropdown(
                                        id="demand-node",
                                        options=[],
                                        placeholder="Выберите узел",
                                    ),

                                    html.Label("Период"),
                                    dcc.Dropdown(
                                        id="demand-period",
                                        options=[],
                                        placeholder="Без периода (базовый)",
                                        clearable=True,
                                    ),

                                    html.Label("Диапазон спроса"),
                                    dcc.RangeSlider(
                                        id="demand-range",
                                        min=0,
                                        max=100,
                                        step=1,
                                        value=[0, 100],
                                        allowCross=False,
                                        tooltip={
                                            "placement": "bottom",
                                            "always_visible": True,
                                        },
                                    ),

                                    html.Label("Цена продажи"),
                                    dcc.Input(
                                        id="demand-price",
                                        type="number",
                                        value=0,
                                        placeholder="Цена",
                                    ),

                                    html.Button(
                                        "Добавить Demand",
                                        id="add-demand-button",
                                        n_clicks=0,
                                    ),

                                    html.Div(
                                        id="demand-status",
                                        className="activity-status",
                                    ),
                                ],
                            ),
                        ],
                    ),

                    # TRANSPORT
                    dcc.Tab(
                        label="Transport",
                        value="transport",
                        children=[
                            html.Div(
                                className="activity-form",
                                children=[
                                    html.Label("Продукт"),
                                    dcc.Dropdown(
                                        id="transport-product",
                                        options=[],
                                        placeholder="Выберите продукт",
                                    ),

                                    html.Label("Начальный узел"),
                                    dcc.Dropdown(
                                        id="transport-source",
                                        options=[],
                                        placeholder="Откуда",
                                    ),

                                    html.Label("Конечный узел"),
                                    dcc.Dropdown(
                                        id="transport-target",
                                        options=[],
                                        placeholder="Куда",
                                    ),

                                    html.Label("Период"),
                                    dcc.Dropdown(
                                        id="transport-period",
                                        options=[],
                                        placeholder="Без периода (базовый)",
                                        clearable=True,
                                    ),

                                    html.Label("Диапазон объёма"),
                                    dcc.RangeSlider(
                                        id="transport-range",
                                        min=0,
                                        max=100,
                                        step=1,
                                        value=[0, 100],
                                        allowCross=False,
                                        tooltip={
                                            "placement": "bottom",
                                            "always_visible": True,
                                        },
                                    ),

                                    html.Label("Стоимость транспортировки"),
                                    dcc.Input(
                                        id="transport-cost",
                                        type="number",
                                        min=0,
                                        value=0,
                                        placeholder="Стоимость",
                                    ),

                                    html.Button(
                                        "Добавить Transport",
                                        id="add-transport-button",
                                        n_clicks=0,
                                    ),

                                    html.Div(
                                        id="transport-status",
                                        className="activity-status",
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

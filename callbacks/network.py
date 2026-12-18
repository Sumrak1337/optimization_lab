from visualization.network_graph import create_graph_elements
from dash import Input, Output, State, html, no_update, ctx

from core.network.network_manager import NetworkManager
from core.network.network_storage import NetworkStorage


def register_network_callbacks(app):
    @app.callback(
        Output("network-creation-status", "children"),
        Output("current-network", "data"),
        Output("created-network-details", "children"),
        Input("create-network-button", "n_clicks"),
        State("network-name", "value"),
        prevent_initial_call=True,
    )
    def create_network_callback(n_clicks, network_name):
        if not network_name or not network_name.strip():
            return (
                html.Span(
                    "Введите название сети.",
                    className="status-error",
                ),
                no_update,
                no_update,
            )

        try:
            # Create a new network object
            network = NetworkManager.create_network(
                name=network_name.strip()
            )

            # Save the network to JSON storage
            storage = NetworkStorage()
            file_path = storage.save(network)

            # Prepare success message
            status = html.Span(
                "Сеть успешно создана!",
                className="status-success",
            )

            # Prepare network information
            details = [
                html.H3(network.name),
                html.P(f"ID сети: {network.id}"),
                html.P("Узлов: 0"),
                html.P("Связей: 0"),
                html.P(f"Файл: {file_path.name}"),
            ]

            return (
                status,
                {"network_id": network.id},
                details,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Не удалось создать сеть: {error}",
                    className="status-error",
                ),
                no_update,
                no_update,
            )

def register_node_callbacks(app):
    @app.callback(
        Output("node-creation-status", "children"),
        Output("nodes-list", "children"),
        Input("add-node-button", "n_clicks"),
        State("node-name", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def add_node_callback(n_clicks, node_name, network_data):
        # Проверяем название
        if not node_name or not node_name.strip():
            return (
                html.Span(
                    "Введите название узла.",
                    className="status-error",
                ),
                no_update,
            )

        # Проверяем выбранную сеть
        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сначала создайте сеть.",
                    className="status-error",
                ),
                no_update,
            )

        try:
            storage = NetworkStorage()

            # Загружаем сеть из JSON
            network = storage.load(network_data["network_id"])

            # Создаём менеджер сети
            manager = NetworkManager(network)

            # Добавляем узел
            node = manager.add_node(
                name=node_name.strip(),
            )

            # Сохраняем обновлённую сеть
            storage.save(network)

            # Формируем обновлённый список узлов
            nodes = [
                html.Div(
                    [
                        html.Strong(item.name),
                        html.Div(
                            f"ID: {item.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for item in network.nodes.values()
            ]

            return (
                html.Span(
                    f"Узел «{node.name}» успешно добавлен!",
                    className="status-success",
                ),
                nodes,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Не удалось добавить узел: {error}",
                    className="status-error",
                ),
                no_update,
            )


def register_edge_options_callback(app):
    @app.callback(
        Output("edge-source", "options"),
        Output("edge-target", "options"),
        Output("edit-edge-source", "options"),
        Output("edit-edge-target", "options"),
        Input("nodes-list", "children"),
        State("current-network", "data"),
    )
    def update_edge_options(nodes_list, network_data):
        if not network_data or not network_data.get("network_id"):
            return [], [], [], []

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            options = [
                {
                    "label": node.name,
                    "value": node.id,
                }
                for node in network.nodes.values()
            ]

            return options, options, options, options

        except Exception:
            return [], [], [], []



def register_edge_callbacks(app):
    @app.callback(
        Output("edge-creation-status", "children"),
        Output("edges-list", "children"),
        Input("add-edge-button", "n_clicks"),
        State("edge-source", "value"),
        State("edge-target", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def add_edge_callback(
        n_clicks,
        source_node_id,
        target_node_id,
        network_data,
    ):
        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сначала создайте сеть.",
                    className="status-error",
                ),
                no_update,
            )

        if not source_node_id or not target_node_id:
            return (
                html.Span(
                    "Выберите оба узла.",
                    className="status-error",
                ),
                no_update,
            )

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            manager = NetworkManager(network)

            edge = manager.add_edge(
                source_node_id=source_node_id,
                target_node_id=target_node_id,
            )

            storage.save(network)

            edges = []

            for item in network.edges.values():
                source = network.nodes[item.source_node_id]
                target = network.nodes[item.target_node_id]

                edges.append(
                    html.Div(
                        [
                            html.Strong(source.name),
                            html.Span(" → "),
                            html.Strong(target.name),
                            html.Div(
                                f"ID: {item.id}",
                                className="node-id",
                            ),
                        ],
                        className="node-list-item",
                    )
                )

            return (
                html.Span(
                    "Связь успешно добавлена!",
                    className="status-success",
                ),
                edges,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Не удалось добавить связь: {error}",
                    className="status-error",
                ),
                no_update,
            )


def register_graph_callbacks(app):
    @app.callback(
        Output("network-graph", "elements"),
        Input("current-network", "data"),
        Input("nodes-list", "children"),
        Input("edges-list", "children"),
    )
    def update_network_graph(network_data, nodes_list, edges_list):
        if not network_data or not network_data.get("network_id"):
            return []

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            return create_graph_elements(network)

        except Exception as error:
            print(f"Ошибка обновления графа: {error}")
            return []


def register_node_selection_callback(app):
    @app.callback(
        Output("selected-node", "data"),
        Output("node-editor-panel", "style"),
        Output("edit-node-name", "value"),
        Input("network-graph", "tapNodeData"),
        prevent_initial_call=True,
    )
    def select_node(node_data):
        if not node_data:
            return no_update, no_update, no_update

        return (
            {
                "node_id": node_data["id"],
            },
            {"display": "block"},
            node_data.get("label", ""),
        )


def register_node_edit_callback(app):
    @app.callback(
        Output("node-edit-status", "children"),
        Output("nodes-list", "children", allow_duplicate=True),
        Input("save-node-button", "n_clicks"),
        State("edit-node-name", "value"),
        State("selected-node", "data"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def save_node_changes(
        n_clicks,
        node_name,
        selected_node,
        network_data,
    ):
        if not selected_node:
            return (
                html.Span(
                    "Сначала выберите узел на графе.",
                    className="status-error",
                ),
                no_update,
            )

        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сеть не выбрана.",
                    className="status-error",
                ),
                no_update,
            )

        if not node_name or not node_name.strip():
            return (
                html.Span(
                    "Название узла не может быть пустым.",
                    className="status-error",
                ),
                no_update,
            )

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            manager = NetworkManager(network)

            manager.update_node(
                node_id=selected_node["node_id"],
                name=node_name.strip(),
            )

            storage.save(network)

            nodes = [
                html.Div(
                    [
                        html.Strong(item.name),
                        # html.Span(
                        #     f" — {item.node_type}",
                        #     className="node-type-label",
                        # ),
                        html.Div(
                            f"ID: {item.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for item in network.nodes.values()
            ]

            return (
                html.Span(
                    "Изменения успешно сохранены!",
                    className="status-success",
                ),
                nodes,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Не удалось сохранить изменения: {error}",
                    className="status-error",
                ),
                no_update,
            )


def register_edge_selection_callback(app):
    @app.callback(
        Output("selected-edge", "data"),
        Output("edge-editor-panel", "style"),
        Output("edit-edge-source", "value"),
        Output("edit-edge-target", "value"),
        Input("network-graph", "tapEdgeData"),
        prevent_initial_call=True,
    )
    def select_edge(edge_data):
        if not edge_data:
            return no_update, no_update, no_update, no_update

        return (
            {"edge_id": edge_data["id"]},
            {"display": "block"},
            edge_data.get("source"),
            edge_data.get("target"),
        )

def register_edge_edit_callback(app):
    @app.callback(
        Output(
            "edge-edit-status",
            "children",
        ),
        Output(
            "edges-list",
            "children",
            allow_duplicate=True,
        ),
        Input("save-edge-button", "n_clicks"),
        State("edit-edge-source", "value"),
        State("edit-edge-target", "value"),
        State("selected-edge", "data"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def save_edge_changes(
        n_clicks,
        source_node_id,
        target_node_id,
        selected_edge,
        network_data,
    ):
        if not selected_edge:
            return (
                html.Span(
                    "Сначала выберите связь на графе.",
                    className="status-error",
                ),
                no_update,
            )

        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сеть не выбрана.",
                    className="status-error",
                ),
                no_update,
            )

        if not source_node_id or not target_node_id:
            return (
                html.Span(
                    "Выберите оба узла.",
                    className="status-error",
                ),
                no_update,
            )

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            manager = NetworkManager(network)

            manager.update_edge(
                edge_id=selected_edge["edge_id"],
                source_node_id=source_node_id,
                target_node_id=target_node_id,
            )

            storage.save(network)

            edges = []

            for item in network.edges.values():
                source = network.nodes[item.source_node_id]
                target = network.nodes[item.target_node_id]

                edges.append(
                    html.Div(
                        [
                            html.Strong(source.name),
                            html.Span(" → "),
                            html.Strong(target.name),
                            html.Div(
                                f"ID: {item.id}",
                                className="node-id",
                            ),
                        ],
                        className="node-list-item",
                    )
                )

            return (
                html.Span(
                    "Связь успешно обновлена!",
                    className="status-success",
                ),
                edges,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Не удалось изменить связь: {error}",
                    className="status-error",
                ),
                no_update,
            )


def register_node_position_callback(app):
    @app.callback(
        Output("position-save-status", "children"),
        Input("network-graph", "elements"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def save_node_positions(elements, network_data):
        if not elements:
            return

        if not network_data or not network_data.get("network_id"):
            return

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            positions_changed = False

            for element in elements:
                data = element.get("data", {})
                position = element.get("position")

                # Пропускаем связи и элементы без координат
                if not position or "source" in data:
                    continue

                node_id = data.get("id")

                if node_id not in network.nodes:
                    continue

                x = position.get("x")
                y = position.get("y")

                if not isinstance(x, (int, float)):
                    continue

                if not isinstance(y, (int, float)):
                    continue

                new_position = {
                    "x": float(x),
                    "y": float(y),
                }

                if network.nodes[node_id].position != new_position:
                    network.nodes[node_id].position = new_position
                    positions_changed = True

            if positions_changed:
                storage.save(network)
                return "Координаты сохранены."
            return no_update

        except Exception as error:
            print(f"Ошибка сохранения координат: {error}")
            return no_update


def register_saved_networks_callback(app):
    @app.callback(
        Output("saved-network-selector", "options"),
        Output("saved-network-info", "children"),
        Input("refresh-saved-networks-button", "n_clicks"),
    )
    def refresh_saved_networks(n_clicks):
        try:
            storage = NetworkStorage()
            networks = storage.list_networks()

            options = [
                {
                    "label": (
                        f"{item['name']} "
                        f"({item['node_count']} узлов, "
                        f"{item['edge_count']} связей)"
                    ),
                    "value": item["id"],
                }
                for item in networks
            ]

            if not networks:
                return (
                    [],
                    html.Span(
                        "Сохранённых сетей пока нет.",
                        className="status-message",
                    ),
                )

            return (
                options,
                html.Span(
                    f"Найдено сетей: {len(networks)}",
                    className="status-success",
                ),
            )

        except Exception as error:
            return (
                [],
                html.Span(
                    f"Не удалось загрузить список: {error}",
                    className="status-error",
                ),
            )


def register_open_network_callback(app):
    @app.callback(
        Output("current-network", "data", allow_duplicate=True),
        Output(
            "created-network-details",
            "children",
            allow_duplicate=True,
        ),
        Output("saved-network-status", "children"),
        Input("open-saved-network-button", "n_clicks"),
        State("saved-network-selector", "value"),
        prevent_initial_call=True,
    )
    def open_saved_network(n_clicks, network_id):
        if not network_id:
            return (
                no_update,
                no_update,
                html.Span(
                    "Сначала выберите сеть.",
                    className="status-error",
                ),
            )

        try:
            storage = NetworkStorage()
            network = storage.load(network_id)

            details = [
                html.H3(network.name),
                html.P(f"ID сети: {network.id}"),
                html.P(f"Узлов: {len(network.nodes)}"),
                html.P(f"Связей: {len(network.edges)}"),
            ]

            return (
                {"network_id": network.id},
                details,
                html.Span(
                    f"Сеть «{network.name}» успешно открыта!",
                    className="status-success",
                ),
            )

        except Exception as error:
            return (
                no_update,
                no_update,
                html.Span(
                    f"Не удалось открыть сеть: {error}",
                    className="status-error",
                ),
            )


def register_node_delete_callback(app):
    @app.callback(
        Output("node-delete-status", "children"),
        Output("nodes-list", "children", allow_duplicate=True),
        Output("edges-list", "children", allow_duplicate=True),
        Output("node-editor-panel", "style", allow_duplicate=True),
        Output("selected-node", "data", allow_duplicate=True),

        Input("delete-node-button", "n_clicks"),

        State("selected-node", "data"),
        State("current-network", "data"),

        prevent_initial_call=True,
    )
    def delete_node_callback(
        n_clicks,
        selected_node,
        network_data,
    ):

        if not selected_node:
            return (
                html.Span(
                    "Сначала выберите узел.",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
                no_update,
            )

        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сеть не выбрана.",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
                no_update,
            )

        try:
            storage = NetworkStorage()

            network = storage.load(
                network_data["network_id"]
            )

            manager = NetworkManager(network)

            node_id = selected_node["node_id"]
            node_name = manager.get_node(node_id).name

            manager.remove_node(node_id)

            storage.save(network)

            nodes = [
                html.Div(
                    [
                        html.Strong(node.name),
                        html.Div(
                            f"ID: {node.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for node in network.nodes.values()
            ]

            edges = [
                html.Div(
                    [
                        html.Strong(
                            network.nodes[edge.source_node_id].name
                        ),
                        html.Span(" → "),
                        html.Strong(
                            network.nodes[edge.target_node_id].name
                        ),
                        html.Div(
                            f"ID: {edge.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for edge in network.edges.values()
            ]

            return (
                html.Span(
                    f"Узел «{node_name}» удалён.",
                    className="status-success",
                ),
                nodes or "Пока узлов нет.",
                edges or "Пока связей нет.",
                {"display": "none"},
                None,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Ошибка удаления: {error}",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
                no_update,
            )


def register_edge_delete_callback(app):

    @app.callback(
        Output("edge-delete-status", "children"),
        Output("edges-list", "children", allow_duplicate=True),
        Output("edge-editor-panel", "style", allow_duplicate=True),
        Output("selected-edge", "data", allow_duplicate=True),

        Input("delete-edge-button", "n_clicks"),

        State("selected-edge", "data"),
        State("current-network", "data"),

        prevent_initial_call=True,
    )
    def delete_edge_callback(
        n_clicks,
        selected_edge,
        network_data,
    ):

        if not selected_edge:
            return (
                html.Span(
                    "Сначала выберите связь.",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
            )

        if not network_data or not network_data.get("network_id"):
            return (
                html.Span(
                    "Сеть не выбрана.",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
            )

        try:
            storage = NetworkStorage()

            network = storage.load(
                network_data["network_id"]
            )

            manager = NetworkManager(network)

            edge_id = selected_edge["edge_id"]

            manager.remove_edge(edge_id)

            storage.save(network)

            edges = [
                html.Div(
                    [
                        html.Strong(
                            network.nodes[edge.source_node_id].name
                        ),
                        html.Span(" → "),
                        html.Strong(
                            network.nodes[edge.target_node_id].name
                        ),
                        html.Div(
                            f"ID: {edge.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for edge in network.edges.values()
            ]

            return (
                html.Span(
                    "Связь успешно удалена!",
                    className="status-success",
                ),
                edges or "Пока связей нет.",
                {"display": "none"},
                None,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Ошибка удаления: {error}",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
            )


def register_product_callbacks(app):

    @app.callback(
        Output("product-status", "children"),
        Output("products-list", "children"),
        Output("supply-product", "options"),
        Output("demand-product", "options"),
        Output("transport-product", "options"),

        Input("add-product-button", "n_clicks"),
        Input("current-network", "data"),

        State("product-name", "value"),
        State("product-unit", "value"),

        prevent_initial_call=False,
    )
    def manage_products(
        n_clicks,
        network_data,
        product_name,
        product_unit,
    ):

        empty_options = []

        if not network_data or not network_data.get("network_id"):
            return (
                no_update,
                "Сначала создайте или откройте сеть.",
                empty_options,
                empty_options,
                empty_options,
            )

        try:
            storage = NetworkStorage()

            network = storage.load(
                network_data["network_id"]
            )

            manager = NetworkManager(network)

            # Создание продукта
            if ctx.triggered_id == "add-product-button":

                if not product_name or not product_name.strip():
                    return (
                        html.Span(
                            "Введите название продукта.",
                            className="status-error",
                        ),
                        no_update,
                        no_update,
                        no_update,
                        no_update,
                    )

                if not product_unit or not product_unit.strip():
                    return (
                        html.Span(
                            "Введите единицу измерения.",
                            className="status-error",
                        ),
                        no_update,
                        no_update,
                        no_update,
                        no_update,
                    )

                product = manager.add_product(
                    name=product_name.strip(),
                    unit=product_unit.strip(),
                )

                storage.save(network)

                status = html.Span(
                    f"Продукт «{product.name}» добавлен!",
                    className="status-success",
                )

            else:
                status = no_update

            # Формируем каталог
            products = [
                html.Div(
                    [
                        html.Strong(product.name),
                        html.Span(
                            f" ({product.unit})"
                        ),
                        html.Div(
                            f"ID: {product.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for product in network.products.values()
            ]

            options = [
                {
                    "label": f"{product.name} ({product.unit})",
                    "value": product.id,
                }
                for product in network.products.values()
            ]

            return (
                status,
                products or "Пока продуктов нет.",
                options,
                options,
                options,
            )

        except Exception as error:
            return (
                html.Span(
                    f"Ошибка работы с продуктами: {error}",
                    className="status-error",
                ),
                no_update,
                no_update,
                no_update,
                no_update,
            )

def register_period_callbacks(app):
    @app.callback(
        Output("period-status", "children"),
        Output("periods-list", "children"),
        Output("period-name", "value"),

        Input("add-period-button", "n_clicks"),
        Input("current-network", "data"),

        State("period-name", "value"),

        prevent_initial_call=False,
    )
    def manage_periods(n_clicks, network_data, period_name):

        if not network_data or not network_data.get("network_id"):
            return no_update, "Сначала создайте или откройте сеть.", no_update

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])
            manager = NetworkManager(network)

            if ctx.triggered_id == "add-period-button":

                if not period_name or not period_name.strip():
                    return (
                        html.Span(
                            "Введите название периода.",
                            className="status-error",
                        ),
                        no_update,
                        no_update,
                    )

                period = manager.add_period(name=period_name.strip())
                storage.save(network)

                status = html.Span(
                    f"Период «{period.name}» добавлен!",
                    className="status-success",
                )
                cleared_input = ""
            else:
                status = no_update
                cleared_input = no_update

            periods = [
                html.Div(
                    [
                        html.Strong(period.name),
                        html.Div(
                            f"ID: {period.id}",
                            className="node-id",
                        ),
                    ],
                    className="node-list-item",
                )
                for period in network.periods.values()
            ]

            return status, periods or "Пока периодов нет.", cleared_input

        except Exception as error:
            return (
                html.Span(
                    f"Ошибка работы с периодами: {error}",
                    className="status-error",
                ),
                no_update,
                no_update,
            )

def register_activity_options_callback(app):
    @app.callback(
        Output("supply-node", "options"),
        Output("demand-node", "options"),
        Output("transport-source", "options"),
        Output("transport-target", "options"),
        Output("supply-period", "options"),
        Output("demand-period", "options"),
        Output("transport-period", "options"),
        Input("nodes-list", "children"),
        Input("periods-list", "children"),
        State("current-network", "data"),
    )
    def update_activity_options(nodes_list, periods_list, network_data):
        if not network_data or not network_data.get("network_id"):
            return [], [], [], [], [], [], []

        try:
            storage = NetworkStorage()
            network = storage.load(network_data["network_id"])

            node_options = [
                {
                    "label": node.name,
                    "value": node.id,
                }
                for node in network.nodes.values()
            ]

            period_options = [
                {
                    "label": period.name,
                    "value": period.id,
                }
                for period in network.periods.values()
            ]

            return (
                node_options,
                node_options,
                node_options,
                node_options,
                period_options,
                period_options,
                period_options,
            )

        except Exception:
            return [], [], [], [], [], [], []

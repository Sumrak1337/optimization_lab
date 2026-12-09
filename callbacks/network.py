from visualization.network_graph import create_graph_elements
from dash import Input, Output, State, html, no_update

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
            return no_update, no_update, no_update, no_update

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
        Output("nodes-list", "children", allow_duplicate=True),
        Output("edges-list", "children", allow_duplicate=True),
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

            edges = []

            for edge in network.edges.values():
                source = network.nodes[edge.source_node_id]
                target = network.nodes[edge.target_node_id]

                edges.append(
                    html.Div(
                        [
                            html.Strong(source.name),
                            html.Span(" → "),
                            html.Strong(target.name),
                            html.Div(
                                f"ID: {edge.id}",
                                className="node-id",
                            ),
                        ],
                        className="node-list-item",
                    )
                )

            details = [
                html.H3(network.name),
                html.P(f"ID сети: {network.id}"),
                html.P(f"Узлов: {len(network.nodes)}"),
                html.P(f"Связей: {len(network.edges)}"),
            ]

            return (
                {"network_id": network.id},
                details,
                nodes or "Пока узлов нет.",
                edges or "Пока связей нет.",
                html.Span(
                    f"Сеть «{network.name}» успешно открыта!",
                    className="status-success",
                ),
            )

        except Exception as error:
            return (
                no_update,
                no_update,
                no_update,
                no_update,
                html.Span(
                    f"Не удалось открыть сеть: {error}",
                    className="status-error",
                ),
            )

from dash import Input, Output, State, html, no_update

from core.network.activity_manager import ActivityManager
from core.network.network_storage import NetworkStorage


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def _error(message):
    return html.Span(message, className="status-error")


def _success(message):
    return html.Span(message, className="status-success")


def _load_network(network_data):
    if not network_data or not network_data.get("network_id"):
        return None
    return NetworkStorage().load(network_data["network_id"])


def _check_range(volume_range):
    """Возвращает ((min, max), None) либо (None, текст_ошибки)."""
    if not volume_range or len(volume_range) != 2:
        return None, "Укажите диапазон объёма."
    try:
        low, high = float(volume_range[0]), float(volume_range[1])
    except (TypeError, ValueError):
        return None, "Диапазон объёма должен быть числом."
    if low < 0 or high < 0:
        return None, "Объём не может быть отрицательным."
    if low > high:
        return None, "Минимум не может быть больше максимума."
    return (low, high), None


def _check_money(value, field_name):
    if value is None or value == "":
        return None, f"Заполните поле «{field_name}»."
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None, f"Поле «{field_name}» должно быть числом."
    if value < 0:
        return None, f"«{field_name}» не может быть отрицательным."
    return value, None


def _period_note(network, period_id):
    if not period_id:
        return ""
    period = network.periods.get(period_id)
    return f", период «{period.name}»" if period else ""


def _fmt(value):
    return f"{value:g}"


def register_activity_callbacks(app):

    # --------------------------------------------------
    # SUPPLY
    # --------------------------------------------------

    @app.callback(
        Output("supply-status", "children"),
        Input("add-supply-button", "n_clicks"),
        State("supply-product", "value"),
        State("supply-node", "value"),
        State("supply-period", "value"),
        State("supply-range", "value"),
        State("supply-cost", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def add_supply(n_clicks, product_id, node_id, period_id,
                   volume_range, cost, network_data):
        if not n_clicks:
            return no_update
        try:
            network = _load_network(network_data)
            if network is None:
                return _error("Сначала создайте или откройте сеть.")
            if not product_id:
                return _error("Выберите продукт.")
            if not node_id:
                return _error("Выберите узел.")

            bounds, err = _check_range(volume_range)
            if err:
                return _error(err)
            cost_value, err = _check_money(cost, "стоимость производства")
            if err:
                return _error(err)

            duplicate = any(
                a.get("product_id") == product_id
                and a.get("node_id") == node_id
                and a.get("period_id") == period_id
                for a in network.activities.supply
            )
            if duplicate:
                return _error(
                    "Такая активность уже существует (продукт + узел + период). "
                    "Измените параметры или удалите существующую."
                )

            manager = ActivityManager(network)
            manager.add_supply(
                product_id, node_id,
                bounds[0], bounds[1], cost_value,
                period_id=period_id,
            )
            NetworkStorage().save(network)

            return _success(
                f"Supply добавлен: «{network.products[product_id].name}» "
                f"@ «{network.nodes[node_id].name}»{_period_note(network, period_id)} — "
                f"объём {_fmt(bounds[0])}–{_fmt(bounds[1])}, "
                f"стоимость {_fmt(cost_value)}."
            )
        except ValueError as error:
            return _error(f"Supply не добавлен: {error}")
        except Exception as error:
            return _error(f"Ошибка сохранения: {error}")

    # --------------------------------------------------
    # DEMAND
    # --------------------------------------------------

    @app.callback(
        Output("demand-status", "children"),
        Input("add-demand-button", "n_clicks"),
        State("demand-product", "value"),
        State("demand-node", "value"),
        State("demand-period", "value"),
        State("demand-range", "value"),
        State("demand-price", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def add_demand(n_clicks, product_id, node_id, period_id,
                   volume_range, price, network_data):
        if not n_clicks:
            return no_update
        try:
            network = _load_network(network_data)
            if network is None:
                return _error("Сначала создайте или откройте сеть.")
            if not product_id:
                return _error("Выберите продукт.")
            if not node_id:
                return _error("Выберите узел.")

            bounds, err = _check_range(volume_range)
            if err:
                return _error(err)
            price_value, err = _check_money(price, "цена продажи")
            if err:
                return _error(err)

            duplicate = any(
                a.get("product_id") == product_id
                and a.get("node_id") == node_id
                and a.get("period_id") == period_id
                for a in network.activities.demand
            )
            if duplicate:
                return _error(
                    "Такая активность уже существует (продукт + узел + период). "
                    "Измените параметры или удалите существующую."
                )

            manager = ActivityManager(network)
            manager.add_demand(
                product_id, node_id,
                bounds[0], bounds[1], price_value,
                period_id=period_id,
            )
            NetworkStorage().save(network)

            return _success(
                f"Demand добавлен: «{network.products[product_id].name}» "
                f"@ «{network.nodes[node_id].name}»{_period_note(network, period_id)} — "
                f"объём {_fmt(bounds[0])}–{_fmt(bounds[1])}, "
                f"цена {_fmt(price_value)}."
            )
        except ValueError as error:
            return _error(f"Demand не добавлен: {error}")
        except Exception as error:
            return _error(f"Ошибка сохранения: {error}")

    # --------------------------------------------------
    # TRANSPORT
    # --------------------------------------------------

    @app.callback(
        Output("transport-status", "children"),
        Input("add-transport-button", "n_clicks"),
        State("transport-product", "value"),
        State("transport-source", "value"),
        State("transport-target", "value"),
        State("transport-period", "value"),
        State("transport-range", "value"),
        State("transport-cost", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def add_transport(n_clicks, product_id, source_id, target_id, period_id,
                      volume_range, cost, network_data):
        if not n_clicks:
            return no_update
        try:
            network = _load_network(network_data)
            if network is None:
                return _error("Сначала создайте или откройте сеть.")
            if not product_id:
                return _error("Выберите продукт.")
            if not source_id or not target_id:
                return _error("Выберите начальный и конечный узлы.")
            if source_id == target_id:
                return _error("Начальный и конечный узлы должны различаться.")

            has_edge = any(
                edge.source_node_id == source_id
                and edge.target_node_id == target_id
                for edge in network.edges.values()
            )
            if not has_edge:
                return _error(
                    "Между этими узлами нет связи. Сначала добавьте связь в графе."
                )

            bounds, err = _check_range(volume_range)
            if err:
                return _error(err)
            cost_value, err = _check_money(cost, "стоимость транспортировки")
            if err:
                return _error(err)

            duplicate = any(
                a.get("product_id") == product_id
                and a.get("source_node_id") == source_id
                and a.get("target_node_id") == target_id
                and a.get("period_id") == period_id
                for a in network.activities.transport
            )
            if duplicate:
                return _error(
                    "Такая активность уже существует (продукт + маршрут + период). "
                    "Измените параметры или удалите существующую."
                )

            manager = ActivityManager(network)
            manager.add_transport(
                product_id, source_id, target_id,
                bounds[0], bounds[1], cost_value,
                period_id=period_id,
            )
            NetworkStorage().save(network)

            return _success(
                f"Transport добавлен: «{network.products[product_id].name}», "
                f"«{network.nodes[source_id].name}» → «{network.nodes[target_id].name}»"
                f"{_period_note(network, period_id)} — "
                f"объём {_fmt(bounds[0])}–{_fmt(bounds[1])}, "
                f"стоимость {_fmt(cost_value)}."
            )
        except ValueError as error:
            return _error(f"Transport не добавлен: {error}")
        except Exception as error:
            return _error(f"Ошибка сохранения: {error}")
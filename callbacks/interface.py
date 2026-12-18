import math
from dash import Input, Output, State, html, dcc, no_update, ctx, ALL

from core.network.network_manager import NetworkManager
from core.network.activity_manager import ActivityManager
from core.network.network_storage import NetworkStorage
from visualization.network_graph import create_graph_elements


def _load(network_data):
    if not network_data or not network_data.get("network_id"):
        return None
    return NetworkStorage().load(network_data["network_id"])


def _ok(m):
    return html.Span(m, className="status-success")


def _err(m):
    return html.Span(m, className="status-error")


def _key(kind, a):
    if kind == "transport":
        return "|".join([kind, a["product_id"], a["source_node_id"], a["target_node_id"], a["period_id"]])
    return "|".join([kind, a["product_id"], a["node_id"], a["period_id"]])


def _parse(key):
    p = key.split("|")
    if p[0] == "transport":
        return p[0], p[1], p[2], p[3], p[4]
    return p[0], p[1], p[2], None, p[3]


def _slider_max(values):
    hi = max(values) if values else 100
    return max(100, int(math.ceil(hi * 1.2)))


def _graph_style(selected_id=None):
    style = [
        {"selector": "node", "style": {
            "label": "data(label)", "background-color": "#1e293b", "color": "#f8fafc",
            "font-size": "12px", "font-weight": "bold", "text-valign": "center", "text-halign": "center",
            "width": "100px", "height": "60px", "shape": "round-rectangle",
            "border-width": 1, "border-color": "#38bdf8", "text-wrap": "wrap", "text-max-width": "90px"}},
        {"selector": "edge", "style": {
            "width": 2, "line-color": "#64748b", "target-arrow-color": "#38bdf8",
            "target-arrow-shape": "triangle", "curve-style": "bezier", "arrow-scale": 1.2}},
    ]
    if selected_id:
        style.append({"selector": f"#{selected_id}", "style": {"border-width": 3, "border-color": "#f59e0b", "line-color": "#f59e0b", "target-arrow-color": "#f59e0b"}})
    return style


def register_interface_callbacks(app):

    # ---------- graph ----------
    @app.callback(
        Output("interface-graph", "elements"),
        Input("current-network", "data"),
        Input("interface-version", "data"),
        prevent_initial_call=True,
    )
    def draw_graph(network_data, version):
        network = _load(network_data)
        return create_graph_elements(network) if network else []

    @app.callback(
        Output("interface-selected", "data"),
        Output("interface-graph", "stylesheet"),
        Input("interface-graph", "tapNodeData"),
        Input("interface-graph", "tapEdgeData"),
        prevent_initial_call=True,
    )
    def select_element(node_data, edge_data):
        if ctx.triggered_id == "interface-graph" and node_data:
            return {"kind": "node", "id": node_data["id"]}, _graph_style(node_data["id"])
        if edge_data:
            return {"kind": "edge", "id": edge_data["id"]}, _graph_style(edge_data["id"])
        return no_update, no_update

    # ---------- options ----------
    @app.callback(
        Output("interface-period", "options"),
        Output("interface-period", "value"),
        Output("interface-act-period", "options"),
        Output("interface-product", "options"),
        Input("current-network", "data"),
        Input("interface-version", "data"),
        State("interface-period", "value"),
        prevent_initial_call=True,
    )
    def fill_options(network_data, version, current_period):
        network = _load(network_data)
        if network is None:
            return [], None, [], []
        periods = [{"label": p.name, "value": pid} for pid, p in network.periods.items()]
        products = [{"label": p.name, "value": pid} for pid, p in network.products.items()]
        value = current_period if current_period in network.periods else (next(iter(network.periods), None))
        return periods, value, periods, products

    # ---------- sidebar ----------
    @app.callback(
        Output("interface-sel-header", "children"),
        Output("interface-cards", "children"),
        Output("interface-add-activity", "style"),
        Output("interface-create-card", "style", allow_duplicate=True),
        Input("interface-selected", "data"),
        Input("interface-version", "data"),
        Input("interface-period", "value"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def render_sidebar(selected, version, period_id, network_data):
        network = _load(network_data)
        if network is None or not selected:
            return "Select a node or an edge.", "", {"display": "none"}, {"display": "none"}

        if selected["kind"] == "node":
            node = network.nodes.get(selected["id"])
            header = f"Node: {node.name}" if node else "Node"
            acts = []
            for kind, group in (("supply", network.activities.supply), ("demand", network.activities.demand)):
                for a in group:
                    if a.get("node_id") == selected["id"] and a.get("period_id") == period_id:
                        acts.append((kind, a))
        else:
            edge = network.edges.get(selected["id"])
            header = f"Edge: {network.nodes[edge.source_node_id].name} → {network.nodes[edge.target_node_id].name}" if edge else "Edge"
            acts = [
                ("transport", a)
                for a in network.activities.transport
                if edge and a.get("source_node_id") == edge.source_node_id
                and a.get("target_node_id") == edge.target_node_id
                and a.get("period_id") == period_id
            ]

        cards = []
        for kind, a in acts:
            key = _key(kind, a)
            money = a.get("cost", a.get("price", 0))
            cards.append(
                html.Div(
                    className="activity-card",
                    children=[
                        html.Div(
                            className="activity-card-header",
                            children=[
                                html.Span(kind.upper(), className=f"badge badge-{kind}"),
                                html.Strong(network.products[a["product_id"]].name),
                                html.Button("Delete", id={"type": "act-delete", "key": key}, n_clicks=0, className="danger-button small"),
                            ],
                        ),
                        html.Div(f"Period: {network.periods[a['period_id']].name}", className="activity-meta"),
                        html.Label("Volume range"),
                        dcc.RangeSlider(
                            id={"type": "act-range", "key": key},
                            min=0, max=_slider_max([a["min"], a["max"]]), step=1,
                            value=[a["min"], a["max"]], allowCross=False,
                            tooltip={"placement": "bottom", "always_visible": True},
                        ),
                        html.Label("Cost" if kind != "demand" else "Price"),
                        dcc.Input(
                            id={"type": "act-money", "key": key},
                            type="number", min=0, value=money, className="text-input", debounce=True,
                        ),
                    ],
                )
            )

        if not cards:
            cards = [html.Div("No activities for this period yet.", className="empty-state-text")]

        return header, cards, {"display": "block"}, {"display": "none"}

    # ---------- create card open / cancel ----------
    @app.callback(
        Output("interface-create-card", "style", allow_duplicate=True),
        Output("interface-act-type", "value"),
        Output("interface-act-type", "style"),
        Output("interface-act-period", "value"),
        Output("interface-product", "value"),
        Output("interface-range", "value"),
        Output("interface-money", "value"),
        Input("interface-add-activity", "n_clicks"),
        State("interface-selected", "data"),
        State("interface-period", "value"),
        prevent_initial_call=True,
    )
    def open_create(n, selected, period_id):
        if not selected:
            return {"display": "none"}, no_update, no_update, no_update, no_update, no_update, no_update
        is_edge = selected["kind"] == "edge"
        return (
            {"display": "block"},
            "transport" if is_edge else "supply",
            {"display": "none"} if is_edge else {"display": "flex"},
            period_id,
            None,
            [0, 100],
            0,
        )

    @app.callback(
        Output("interface-create-card", "style", allow_duplicate=True),
        Input("interface-cancel-activity", "n_clicks"),
        prevent_initial_call=True,
    )
    def cancel_create(n):
        return {"display": "none"}

    # ---------- save new activity ----------
    @app.callback(
        Output("interface-version", "data", allow_duplicate=True),
        Output("interface-status", "children", allow_duplicate=True),
        Output("interface-create-card", "style", allow_duplicate=True),
        Input("interface-save-activity", "n_clicks"),
        State("interface-act-type", "value"),
        State("interface-product", "value"),
        State("interface-act-period", "value"),
        State("interface-range", "value"),
        State("interface-money", "value"),
        State("interface-selected", "data"),
        State("current-network", "data"),
        State("interface-version", "data"),
        prevent_initial_call=True,
    )
    def save_activity(n, kind, product_id, period_id, rng, money, selected, network_data, version):
        network = _load(network_data)
        if network is None:
            return no_update, _err("No network."), no_update
        if not selected:
            return no_update, _err("Select a node or edge first."), no_update
        if not product_id:
            return no_update, _err("Select a product."), no_update
        if not period_id:
            return no_update, _err("Period is required."), no_update
        if not rng or len(rng) != 2 or rng[0] > rng[1]:
            return no_update, _err("Invalid volume range."), no_update
        if money is None or float(money) < 0:
            return no_update, _err("Cost/price must be a non-negative number."), no_update

        lo, hi, val = float(rng[0]), float(rng[1]), float(money)
        manager = ActivityManager(network)
        try:
            if selected["kind"] == "node":
                node_id = selected["id"]
                if kind == "supply":
                    manager.add_supply(product_id, node_id, lo, hi, val, period_id=period_id)
                else:
                    manager.add_demand(product_id, node_id, lo, hi, val, period_id=period_id)
            else:
                edge = network.edges[selected["id"]]
                manager.add_transport(product_id, edge.source_node_id, edge.target_node_id, lo, hi, val, period_id=period_id)
            NetworkStorage().save(network)
            return (version or 0) + 1, _ok("Activity added."), {"display": "none"}
        except Exception as e:
            return no_update, _err(str(e)), no_update

    # ---------- live sliders ----------
    @app.callback(
        Output("interface-version", "data", allow_duplicate=True),
        Output("interface-status", "children", allow_duplicate=True),
        Input({"type": "act-range", "key": ALL}, "value"),
        State("current-network", "data"),
        State("interface-version", "data"),
        prevent_initial_call=True,
    )
    def update_range(values, network_data, version):
        triggered = ctx.triggered_id
        if not triggered or not ctx.triggered:
            return no_update, no_update
        network = _load(network_data)
        if network is None:
            return no_update, no_update
        kind, product_id, n1, n2, period_id = _parse(triggered["key"])
        rng = ctx.triggered[0]["value"]
        if not rng:
            return no_update, no_update
        lo, hi = float(rng[0]), float(rng[1])
        manager = ActivityManager(network)
        try:
            if kind == "supply":
                manager.update_supply(product_id, n1, period_id, min=lo, max=hi)
            elif kind == "demand":
                manager.update_demand(product_id, n1, period_id, min=lo, max=hi)
            else:
                manager.update_transport(product_id, n1, n2, period_id, min=lo, max=hi)
            NetworkStorage().save(network)
            return (version or 0) + 1, _ok("Range saved.")
        except Exception as e:
            return no_update, _err(str(e))

    # ---------- live cost / price ----------
    @app.callback(
        Output("interface-version", "data", allow_duplicate=True),
        Output("interface-status", "children", allow_duplicate=True),
        Input({"type": "act-money", "key": ALL}, "value"),
        State("current-network", "data"),
        State("interface-version", "data"),
        prevent_initial_call=True,
    )
    def update_money(values, network_data, version):
        triggered = ctx.triggered_id
        if not triggered or not ctx.triggered:
            return no_update, no_update
        val = ctx.triggered[0]["value"]
        if val is None or val == "":
            return no_update, no_update
        network = _load(network_data)
        if network is None:
            return no_update, no_update
        kind, product_id, n1, n2, period_id = _parse(triggered["key"])
        manager = ActivityManager(network)
        try:
            v = float(val)
            if kind == "supply":
                manager.update_supply(product_id, n1, period_id, cost=v)
            elif kind == "demand":
                manager.update_demand(product_id, n1, period_id, price=v)
            else:
                manager.update_transport(product_id, n1, n2, period_id, cost=v)
            NetworkStorage().save(network)
            return (version or 0) + 1, _ok("Value saved.")
        except Exception as e:
            return no_update, _err(str(e))

    # ---------- delete activity ----------
    @app.callback(
        Output("interface-version", "data", allow_duplicate=True),
        Output("interface-status", "children", allow_duplicate=True),
        Input({"type": "act-delete", "key": ALL}, "n_clicks"),
        State("current-network", "data"),
        State("interface-version", "data"),
        prevent_initial_call=True,
    )
    def delete_activity(n_clicks, network_data, version):
        triggered = ctx.triggered_id
        if not triggered:
            return no_update, no_update
        network = _load(network_data)
        if network is None:
            return no_update, no_update
        kind, product_id, n1, n2, period_id = _parse(triggered["key"])
        manager = ActivityManager(network)
        try:
            if kind == "supply":
                manager.remove_supply(product_id, n1, period_id)
            elif kind == "demand":
                manager.remove_demand(product_id, n1, period_id)
            else:
                manager.remove_transport(product_id, n1, n2, period_id)
            NetworkStorage().save(network)
            return (version or 0) + 1, _ok("Activity deleted.")
        except Exception as e:
            return no_update, _err(str(e))

    # ---------- model-input mirror (selected period slice) ----------
    @app.callback(
        Output("model-input", "data"),
        Output("model-input-summary", "children"),
        Input("interface-version", "data"),
        Input("interface-period", "value"),
        Input("current-network", "data"),
        prevent_initial_call=True,
    )
    def build_mirror(version, period_id, network_data):
        empty = {"supply": [], "demand": [], "transport": []}
        network = _load(network_data)
        if network is None or not period_id:
            return empty, "Model input: empty"

        def sel(group):
            return [a for a in group if a.get("period_id") == period_id]

        supply = [
            {"product_id": a["product_id"], "node_id": a["node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "cost": float(a["cost"])}
            for a in sel(network.activities.supply)
        ]
        demand = [
            {"product_id": a["product_id"], "node_id": a["node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "price": float(a["price"])}
            for a in sel(network.activities.demand)
        ]
        transport = [
            {"product_id": a["product_id"], "from_node_id": a["source_node_id"], "to_node_id": a["target_node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "cost": float(a["cost"])}
            for a in sel(network.activities.transport)
        ]
        mirror = {"supply": supply, "demand": demand, "transport": transport}
        summary = f"Model input · S:{len(supply)} D:{len(demand)} T:{len(transport)}"

        return mirror, summary

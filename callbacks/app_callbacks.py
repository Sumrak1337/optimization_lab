import math
from dash import Input, Output, State, html, dcc, no_update, ctx, ALL

from core.state import (new_id, empty_network, empty_sets, empty_activities,
                        graph_elements, act_key, parse_key, find_activity, model_input)
from core.network import storage
from dashboard.pages import PAGES
from visualization.network_graph import highlight_style

DIR = storage.DEFAULT_DIR


def _ok(m):
    return html.Span(m, className="status-success")


def _err(m):
    return html.Span(m, className="status-error")


def _node_options(network):
    return [{"label": n["name"], "value": n["node_id"]} for n in network["nodes"]]


def _product_options(sets):
    return [{"label": p["name"], "value": p["product_id"]} for p in sets["products"]]


def _period_options(sets):
    return [{"label": p["name"], "value": p["period_id"]} for p in sets["periods"]]


def _name(items, key, value):
    for it in items:
        if it[key] == value:
            return it["name"]
    return value


def _slider_max(vals):
    return max(100, int(math.ceil(max(vals) * 1.2)))


def register_navigation(app):
    @app.callback(
        Output("page-content", "children"),
        Output("breadcrumb-current", "children"),
        Output("nav-overview", "className"),
        Output("nav-network", "className"),
        Output("nav-data", "className"),
        Output("nav-interface", "className"),
        Output("nav-scenarios", "className"),
        Input("url", "pathname"),
    )
    def display_page(pathname):
        title, layout = PAGES.get(pathname, PAGES["/"])
        cls = lambda p: "nav-item active" if pathname == p else "nav-item"
        return layout(), title, cls("/"), cls("/network"), cls("/data"), cls("/interface"), cls("/scenarios")


def register_overview(app):
    @app.callback(
        Output("overview-stats", "children"),
        Input("network-store", "data"),
        Input("sets-store", "data"),
        Input("activities-store", "data"),
    )
    def stats(network, sets, activities):
        def card(t, v):
            return html.Div([html.Div(t, className="stat-title"),
                             html.Div(str(v), className="stat-value")], className="stat-card")
        n_act = sum(len(activities[k]) for k in ("supply", "demand", "transport"))
        return [card("NODES", len(network["nodes"])), card("EDGES", len(network["edges"])),
                card("PRODUCTS", len(sets["products"])), card("PERIODS", len(sets["periods"])),
                card("ACTIVITIES", n_act)]


def register_network_designer(app):
    @app.callback(
        Output("nd-graph", "elements"),
        Output("nd-nodes-list", "children"),
        Output("nd-edges-list", "children"),
        Output("nd-edge-source", "options"),
        Output("nd-edge-target", "options"),
        Input("network-page", "id"),
        Input("network-store", "data"),
    )
    def render(network_id, network):
        opts = _node_options(network)
        nodes = [html.Div(f"{n['name']}", className="node-list-item") for n in network["nodes"]] or "No nodes."
        edges = [html.Div(f"{_name(network['nodes'],'node_id',e['from_node_id'])} → "
                          f"{_name(network['nodes'],'node_id',e['to_node_id'])}", className="node-list-item")
                 for e in network["edges"]] or "No edges."
        return graph_elements(network), nodes, edges, opts, opts

    @app.callback(
        Output("network-store", "data", allow_duplicate=True),
        Output("nd-status", "children", allow_duplicate=True),
        Output("nd-node-name", "value"),
        Input("nd-add-node", "n_clicks"),
        State("nd-node-name", "value"),
        State("network-store", "data"),
        prevent_initial_call=True,
    )
    def add_node(n, name, network):
        if not name or not name.strip():
            return no_update, _err("Enter a node name."), no_update
        network = {**network, "nodes": network["nodes"] + [{"node_id": new_id(), "name": name.strip()}]}
        return network, _ok("Node added."), ""

    @app.callback(
        Output("network-store", "data", allow_duplicate=True),
        Output("nd-status", "children", allow_duplicate=True),
        Input("nd-add-edge", "n_clicks"),
        State("nd-edge-source", "value"),
        State("nd-edge-target", "value"),
        State("network-store", "data"),
        prevent_initial_call=True,
    )
    def add_edge(n, src, tgt, network):
        if not src or not tgt:
            return no_update, _err("Select both nodes.")
        if src == tgt:
            return no_update, _err("Nodes must differ.")
        if any(e["from_node_id"] == src and e["to_node_id"] == tgt for e in network["edges"]):
            return no_update, _err("Edge already exists.")
        network = {**network, "edges": network["edges"] + [{"edge_id": new_id(), "from_node_id": src, "to_node_id": tgt}]}
        return network, _ok("Edge added.")


def register_data(app):
    @app.callback(
        Output("data-products-list", "children"),
        Output("data-periods-list", "children"),
        Input("data-page", "id"),
        Input("sets-store", "data"),
    )
    def render(data_page_id, sets):
        def rows(items, kind, idkey):
            if not items:
                return "Nothing yet."
            return [html.Div(className="data-row", children=[
                dcc.Input(id={"type": f"{kind}-rename", "id": it[idkey]}, value=it["name"],
                          type="text", className="text-input", debounce=True),
                html.Button("Save", id={"type": f"{kind}-save", "id": it[idkey]}, n_clicks=0, className="secondary-button"),
                html.Button("Delete", id={"type": f"{kind}-delete", "id": it[idkey]}, n_clicks=0, className="danger-button"),
            ]) for it in items]
        return rows(sets["products"], "product", "product_id"), rows(sets["periods"], "period", "period_id")

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Output("data-product-name", "value"),
        Input("data-add-product", "n_clicks"),
        State("data-product-name", "value"),
        State("sets-store", "data"),
        prevent_initial_call=True,
    )
    def add_product(n, name, sets):
        if not name or not name.strip():
            return no_update, _err("Enter a product name."), no_update
        sets = {**sets, "products": sets["products"] + [{"product_id": new_id(), "name": name.strip(), "unit": "unit"}]}
        return sets, _ok("Product added."), ""

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Output("data-period-name", "value"),
        Input("data-add-period", "n_clicks"),
        State("data-period-name", "value"),
        State("sets-store", "data"),
        prevent_initial_call=True,
    )
    def add_period(n, name, sets):
        if not name or not name.strip():
            return no_update, _err("Enter a period name."), no_update
        sets = {**sets, "periods": sets["periods"] + [{"period_id": new_id(), "name": name.strip()}]}
        return sets, _ok("Period added."), ""

    def _rename(kind, idkey, sets, triggered):
        idx = next(i for i, x in enumerate(ctx.inputs_list[0]) if x["id"] == triggered)
        new_name = ctx.states_list[0][idx]["value"]
        items = [dict(it) for it in sets[kind]]
        for it in items:
            if it[idkey] == triggered["id"]:
                it["name"] = (new_name or "").strip() or it["name"]
        return {**sets, kind: items}

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Input({"type": "product-save", "id": ALL}, "n_clicks"),
        State({"type": "product-rename", "id": ALL}, "value"),
        State("sets-store", "data"),
        prevent_initial_call=True,
    )
    def rename_product(n, names, sets):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update
        return _rename("products", "product_id", sets, ctx.triggered_id), _ok("Renamed.")

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Input({"type": "period-save", "id": ALL}, "n_clicks"),
        State({"type": "period-rename", "id": ALL}, "value"),
        State("sets-store", "data"),
        prevent_initial_call=True,
    )
    def rename_period(n, names, sets):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update
        return _rename("periods", "period_id", sets, ctx.triggered_id), _ok("Renamed.")

    def _delete(kind, idkey, sets, activities, pid):
        sets = {**sets, kind: [it for it in sets[kind] if it[idkey] != pid]}
        activities = {k: [a for a in activities[k]
                          if not (a.get("product_id") == pid if kind == "products" else a.get("period_id") == pid)]
                      for k in activities}
        return sets, activities

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("activities-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Input({"type": "product-delete", "id": ALL}, "n_clicks"),
        State("sets-store", "data"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def delete_product(n, sets, activities):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update, no_update
        s, a = _delete("products", "product_id", sets, activities, ctx.triggered_id["id"])
        return s, a, _ok("Product deleted (linked activities removed).")

    @app.callback(
        Output("sets-store", "data", allow_duplicate=True),
        Output("activities-store", "data", allow_duplicate=True),
        Output("data-status", "children", allow_duplicate=True),
        Input({"type": "period-delete", "id": ALL}, "n_clicks"),
        State("sets-store", "data"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def delete_period(n, sets, activities):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update, no_update
        s, a = _delete("periods", "period_id", sets, activities, ctx.triggered_id["id"])
        return s, a, _ok("Period deleted (linked activities removed).")


def _sidebar(network, sets, activities, selected, period_id):
    if not selected:
        return "Select a node or an edge.", "", {"display": "none"}
    if selected["kind"] == "node":
        header = "Node: " + _name(network["nodes"], "node_id", selected["id"])
        acts = [(k, a) for k in ("supply", "demand") for a in activities[k]
                if a["node_id"] == selected["id"] and a["period_id"] == period_id]
    else:
        edge = next((e for e in network["edges"] if e["edge_id"] == selected["id"]), None)
        if not edge:
            return "Edge", "", {"display": "none"}
        header = "Edge: {} → {}".format(_name(network["nodes"], "node_id", edge["from_node_id"]),
                                        _name(network["nodes"], "node_id", edge["to_node_id"]))
        acts = [("transport", a) for a in activities["transport"]
                if a["from_node_id"] == edge["from_node_id"] and a["to_node_id"] == edge["to_node_id"]
                and a["period_id"] == period_id]

    cards = []
    for kind, a in acts:
        key = act_key(kind, a)
        money = a.get("cost", a.get("price", 0))
        cards.append(html.Div(className="activity-card", children=[
            html.Div(className="activity-card-header", children=[
                html.Span(kind.upper(), className=f"badge badge-{kind}"),
                html.Strong(_name(sets["products"], "product_id", a["product_id"])),
                html.Button("Delete", id={"type": "act-delete", "key": key}, n_clicks=0,
                            className="danger-button small"),
            ]),
            html.Div("Period: " + _name(sets["periods"], "period_id", a["period_id"]), className="activity-meta"),
            html.Label("Volume range"),
            dcc.RangeSlider(id={"type": "act-range", "key": key}, min=0,
                            max=_slider_max([a["min"], a["max"]]), step=1, value=[a["min"], a["max"]],
                            allowCross=False, tooltip={"placement": "bottom", "always_visible": True}),
            html.Label("Price" if kind == "demand" else "Cost"),
            dcc.Input(id={"type": "act-money", "key": key}, type="number", min=0, value=money,
                      className="text-input", debounce=True),
        ]))
    if not cards:
        cards = [html.Div("No activities for this period yet.", className="empty-state-text")]
    return header, cards, {"display": "block"}


def register_interface(app):
    @app.callback(
        Output("if-graph", "elements"),
        Output("if-period", "options"),
        Output("if-period", "value"),
        Output("if-act-period", "options"),
        Output("if-product", "options"),
        Output("if-summary", "children"),
        Input("interface-page", "id"),
        Input("network-store", "data"),
        Input("sets-store", "data"),
        Input("activities-store", "data"),
        State("if-period", "value"),
    )
    def render(interface_page_id, network, sets, activities, current_period):
        periods = _period_options(sets)
        value = current_period if current_period in [p["value"] for p in periods] else (periods[0]["value"] if periods else None)
        mi = model_input(activities, value)
        summary = f"Model input · S:{len(mi['supply'])} D:{len(mi['demand'])} T:{len(mi['transport'])}"
        return graph_elements(network), periods, value, periods, _product_options(sets), summary

    @app.callback(
        Output("if-header", "children"),
        Output("if-cards", "children"),
        Output("if-add-activity", "style"),
        Output("if-graph", "stylesheet"),
        Output("if-create-card", "style"),
        Input("if-graph", "tapNodeData"),
        Input("if-graph", "tapEdgeData"),
        Input("activities-store", "data"),
        Input("if-period", "value"),
        State("network-store", "data"),
        State("sets-store", "data"),
        prevent_initial_call=True,
    )
    def select(node_data, edge_data, activities, period_id, network, sets):
        if ctx.triggered_id == "if-graph" and node_data:
            selected = {"kind": "node", "id": node_data["id"]}
        elif edge_data:
            selected = {"kind": "edge", "id": edge_data["id"]}
        else:
            selected = None
        header, cards, add_style = _sidebar(network, sets, activities, selected, period_id)
        sid = selected["id"] if selected else None
        return header, cards, add_style, highlight_style(sid), {"display": "none"}

    @app.callback(
        Output("if-create-card", "style", allow_duplicate=True),
        Output("if-act-type", "value"),
        Output("if-act-type", "style"),
        Output("if-act-period", "value"),
        Output("if-product", "value"),
        Output("if-range", "value"),
        Output("if-money", "value"),
        Input("if-add-activity", "n_clicks"),
        State("if-graph", "tapNodeData"),
        State("if-graph", "tapEdgeData"),
        State("if-period", "value"),
        prevent_initial_call=True,
    )
    def open_create(n, node_data, edge_data, period_id):
        is_edge = bool(edge_data) and not node_data
        return ({"display": "block"}, "transport" if is_edge else "supply",
                {"display": "none"} if is_edge else {"display": "flex"},
                period_id, None, [0, 100], 0)

    @app.callback(
        Output("if-create-card", "style", allow_duplicate=True),
        Input("if-cancel-activity", "n_clicks"),
        prevent_initial_call=True,
    )
    def cancel(n):
        return {"display": "none"}

    @app.callback(
        Output("activities-store", "data", allow_duplicate=True),
        Output("if-status", "children", allow_duplicate=True),
        Output("if-create-card", "style", allow_duplicate=True),
        Input("if-save-activity", "n_clicks"),
        State("if-act-type", "value"),
        State("if-product", "value"),
        State("if-act-period", "value"),
        State("if-range", "value"),
        State("if-money", "value"),
        State("if-graph", "tapNodeData"),
        State("if-graph", "tapEdgeData"),
        State("network-store", "data"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def save_activity(n, kind, product_id, period_id, rng, money, node_data, edge_data, network, activities):
        if not product_id:
            return no_update, _err("Select a product."), no_update
        if not period_id:
            return no_update, _err("Period is required."), no_update
        if not rng or rng[0] > rng[1] or money is None or float(money) < 0:
            return no_update, _err("Invalid range or cost/price."), no_update
        lo, hi, val = float(rng[0]), float(rng[1]), float(money)
        activities = {k: list(activities[k]) for k in activities}
        if node_data:
            node_id = node_data["id"]
            if find_activity(activities, kind, product_id, node_id, None, period_id):
                return no_update, _err("Activity already exists."), no_update
            entry = {"product_id": product_id, "node_id": node_id, "period_id": period_id,
                     "min": lo, "max": hi, ("price" if kind == "demand" else "cost"): val}
            activities[kind].append(entry)
        elif edge_data:
            edge = next(e for e in network["edges"] if e["edge_id"] == edge_data["id"])
            if find_activity(activities, "transport", product_id, edge["from_node_id"], edge["to_node_id"], period_id):
                return no_update, _err("Activity already exists."), no_update
            activities["transport"].append({"product_id": product_id, "from_node_id": edge["from_node_id"],
                                            "to_node_id": edge["to_node_id"], "period_id": period_id,
                                            "min": lo, "max": hi, "cost": val})
        else:
            return no_update, _err("Select a node or edge."), no_update
        return activities, _ok("Activity added."), {"display": "none"}

    def _mutate(triggered, activities, apply):
        kind, product_id, n1, n2, period_id = parse_key(triggered["key"])
        a = find_activity(activities, kind, product_id, n1, n2, period_id)
        if a is None:
            return None
        activities = {k: [dict(x) for x in activities[k]] for k in activities}
        target = find_activity(activities, kind, product_id, n1, n2, period_id)
        apply(target)
        return activities

    @app.callback(
        Output("activities-store", "data", allow_duplicate=True),
        Output("if-status", "children", allow_duplicate=True),
        Input({"type": "act-range", "key": ALL}, "value"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def update_range(values, activities):
        if not ctx.triggered or not ctx.triggered_id:
            return no_update, no_update
        rng = ctx.triggered[0]["value"]
        if not rng:
            return no_update, no_update
        kind, pid, n1, n2, period = parse_key(ctx.triggered_id["key"])
        cur = find_activity(activities, kind, pid, n1, n2, period)
        if cur and float(cur["min"]) == float(rng[0]) and float(cur["max"]) == float(rng[1]):
            return no_update, no_update
        new = _mutate(ctx.triggered_id, activities, lambda a: a.update(min=float(rng[0]), max=float(rng[1])))
        return (new, _ok("Range saved.")) if new else (no_update, no_update)

    @app.callback(
        Output("activities-store", "data", allow_duplicate=True),
        Output("if-status", "children", allow_duplicate=True),
        Input({"type": "act-money", "key": ALL}, "value"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def update_money(values, activities):
        if not ctx.triggered or not ctx.triggered_id:
            return no_update, no_update
        val = ctx.triggered[0]["value"]
        if val is None or val == "":
            return no_update, no_update
        kind, pid, n1, n2, period = parse_key(ctx.triggered_id["key"])
        field = "price" if kind == "demand" else "cost"
        cur = find_activity(activities, kind, pid, n1, n2, period)
        if cur and float(cur.get(field, 0)) == float(val):
            return no_update, no_update
        new = _mutate(ctx.triggered_id, activities, lambda a: a.update({field: float(val)}))
        return (new, _ok("Value saved.")) if new else (no_update, no_update)

    @app.callback(
        Output("activities-store", "data", allow_duplicate=True),
        Output("if-status", "children", allow_duplicate=True),
        Input({"type": "act-delete", "key": ALL}, "n_clicks"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def delete_activity(n, activities):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update
        kind, pid, n1, n2, period = parse_key(ctx.triggered_id["key"])
        activities = {k: [a for a in activities[k]
                          if not (a["product_id"] == pid and a.get("period_id") == period
                                  and (a.get("from_node_id") == n1 and a.get("to_node_id") == n2 if kind == "transport"
                                       else a.get("node_id") == n1))]
                      for k in activities}
        return activities, _ok("Activity deleted.")


def register_scenarios(app):
    @app.callback(
        Output("sc-open-select", "options", allow_duplicate=True),
        Output("sc-current", "children"),
        Input("url", "pathname"),
        Input("scenarios-page", "id"),
        Input("network-store", "data"),
        prevent_initial_call=True,
    )
    def render(pathname, scenarios_page_id, network):
        return storage.list_bundles(DIR), "Current: " + network.get("name", "—")

    @app.callback(
        Output("network-store", "data", allow_duplicate=True),
        Output("sets-store", "data", allow_duplicate=True),
        Output("activities-store", "data", allow_duplicate=True),
        Output("sc-status", "children"),
        Output("sc-name", "value"),
        Input("sc-create", "n_clicks"),
        State("sc-name", "value"),
        prevent_initial_call=True,
    )
    def create(n, name):
        if not name or not name.strip():
            return no_update, no_update, no_update, _err("Enter a name."), no_update
        return empty_network(name.strip()), empty_sets(), empty_activities(), _ok("Network created."), ""

    @app.callback(
        Output("sc-status", "children", allow_duplicate=True),
        Output("sc-open-select", "options", allow_duplicate=True),
        Input("sc-save", "n_clicks"),
        State("network-store", "data"),
        State("sets-store", "data"),
        State("activities-store", "data"),
        prevent_initial_call=True,
    )
    def save(n, network, sets, activities):
        try:
            storage.save_bundle(DIR, network, sets, activities)
            return _ok("Saved."), storage.list_bundles(DIR)
        except Exception as e:
            return _err(str(e)), no_update

    @app.callback(
        Output("network-store", "data", allow_duplicate=True),
        Output("sets-store", "data", allow_duplicate=True),
        Output("activities-store", "data", allow_duplicate=True),
        Output("sc-status", "children", allow_duplicate=True),
        Input("sc-open", "n_clicks"),
        State("sc-open-select", "value"),
        prevent_initial_call=True,
    )
    def open_net(n, filename):
        if not filename:
            return no_update, no_update, no_update, _err("Select a network.")
        try:
            network, sets, activities = storage.load_bundle(DIR, filename)
            return network, sets, activities, _ok("Opened.")
        except Exception as e:
            return no_update, no_update, no_update, _err(str(e))

from dash import Input, Output, State, html, no_update, ctx, ALL, dcc

from core.network.network_manager import NetworkManager
from core.network.network_storage import NetworkStorage


def _load(network_data):
    if not network_data or not network_data.get("network_id"):
        return None
    return NetworkStorage().load(network_data["network_id"])


def _ok(msg):
    return html.Span(msg, className="status-success")


def _err(msg):
    return html.Span(msg, className="status-error")


def _activity_refs(network, field, value):
    return sum(
        1
        for group in (network.activities.supply, network.activities.demand, network.activities.transport)
        for a in group
        if a.get(field) == value
    )


def _strip_activities(network, field, value):
    for group in (network.activities.supply, network.activities.demand, network.activities.transport):
        group[:] = [a for a in group if a.get(field) != value]


def register_data_callbacks(app):

    # ---------- render lists ----------
    @app.callback(
        Output("data-products-list", "children"),
        Input("data-version", "data"),
        Input("current-network", "data"),
        prevent_initial_call=True,
    )
    def render_products(version, network_data):
        network = _load(network_data)
        if network is None:
            return "Create or open a network first."
        if not network.products:
            return "No products yet."
        return [
            html.Div(
                className="data-row",
                children=[
                    dcc.Input(
                        id={"type": "product-rename", "id": pid},
                        value=p.name,
                        type="text",
                        className="text-input",
                        debounce=True,
                    ),
                    html.Button("Save", id={"type": "product-save", "id": pid}, n_clicks=0, className="secondary-button"),
                    html.Button("Delete", id={"type": "product-delete", "id": pid}, n_clicks=0, className="danger-button"),
                ],
            )
            for pid, p in network.products.items()
        ]

    @app.callback(
        Output("data-periods-list", "children"),
        Input("data-version", "data"),
        Input("current-network", "data"),
        prevent_initial_call=True,
    )
    def render_periods(version, network_data):
        network = _load(network_data)
        if network is None:
            return "Create or open a network first."
        if not network.periods:
            return "No periods yet."
        return [
            html.Div(
                className="data-row",
                children=[
                    dcc.Input(
                        id={"type": "period-rename", "id": pid},
                        value=p.name,
                        type="text",
                        className="text-input",
                        debounce=True,
                    ),
                    html.Button("Save", id={"type": "period-save", "id": pid}, n_clicks=0, className="secondary-button"),
                    html.Button("Delete", id={"type": "period-delete", "id": pid}, n_clicks=0, className="danger-button"),
                ],
            )
            for pid, p in network.periods.items()
        ]

    # ---------- add ----------
    @app.callback(
        Output("data-product-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Output("data-product-name", "value"),
        Input("data-add-product", "n_clicks"),
        State("data-product-name", "value"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def add_product(n, name, network_data, version):
        network = _load(network_data)
        if network is None:
            return _err("Create or open a network first."), no_update, no_update
        try:
            NetworkManager(network).add_product(name=name, unit="unit")
            NetworkStorage().save(network)
            return _ok(f"Product '{name}' added."), (version or 0) + 1, ""
        except Exception as e:
            return _err(str(e)), no_update, no_update

    @app.callback(
        Output("data-period-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Output("data-period-name", "value"),
        Input("data-add-period", "n_clicks"),
        State("data-period-name", "value"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def add_period(n, name, network_data, version):
        network = _load(network_data)
        if network is None:
            return _err("Create or open a network first."), no_update, no_update
        try:
            NetworkManager(network).add_period(name=name)
            NetworkStorage().save(network)
            return _ok(f"Period '{name}' added."), (version or 0) + 1, ""
        except Exception as e:
            return _err(str(e)), no_update, no_update

    # ---------- rename ----------
    def _rename(kind, update_fn, network_data, version):
        triggered = ctx.triggered_id
        if not triggered:
            return no_update, no_update
        idx = next(i for i, item in enumerate(ctx.inputs_list[0]) if item["id"] == triggered)
        new_name = ctx.states_list[0][idx]["value"]
        entity_id = triggered["id"]
        network = _load(network_data)
        if network is None:
            return _err("No network."), no_update
        try:
            update_fn(NetworkManager(network), entity_id, new_name)
            NetworkStorage().save(network)
            return _ok("Renamed."), (version or 0) + 1
        except Exception as e:
            return _err(str(e)), no_update

    @app.callback(
        Output("data-product-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Input({"type": "product-save", "id": ALL}, "n_clicks"),
        State({"type": "product-rename", "id": ALL}, "value"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def rename_product(n_clicks, names, network_data, version):
        return _rename("product", lambda m, pid, name: m.update_product(pid, name=name), network_data, version)

    @app.callback(
        Output("data-period-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Input({"type": "period-save", "id": ALL}, "n_clicks"),
        State({"type": "period-rename", "id": ALL}, "value"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def rename_period(n_clicks, names, network_data, version):
        return _rename("period", lambda m, pid, name: m.update_period(pid, name=name), network_data, version)

    # ---------- delete: arm confirm ----------
    @app.callback(
        Output("product-delete-confirm", "message"),
        Output("product-delete-confirm", "displayed"),
        Output("pending-product-delete", "data"),
        Input({"type": "product-delete", "id": ALL}, "n_clicks"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def arm_product_delete(n_clicks, network_data):
        triggered = ctx.triggered_id
        if not triggered:
            return no_update, no_update, no_update
        network = _load(network_data)
        pid = triggered["id"]
        name = network.products[pid].name if network and pid in network.products else pid
        refs = _activity_refs(network, "product_id", pid) if network else 0
        return (
            f"Delete product '{name}'? {refs} linked activities will also be removed.",
            True,
            pid,
        )

    @app.callback(
        Output("period-delete-confirm", "message"),
        Output("period-delete-confirm", "displayed"),
        Output("pending-period-delete", "data"),
        Input({"type": "period-delete", "id": ALL}, "n_clicks"),
        State("current-network", "data"),
        prevent_initial_call=True,
    )
    def arm_period_delete(n_clicks, network_data):
        triggered = ctx.triggered_id
        if not triggered:
            return no_update, no_update, no_update
        network = _load(network_data)
        pid = triggered["id"]
        name = network.periods[pid].name if network and pid in network.periods else pid
        refs = _activity_refs(network, "period_id", pid) if network else 0
        return (
            f"Delete period '{name}'? {refs} linked activities will also be removed.",
            True,
            pid,
        )

    # ---------- delete: execute ----------
    @app.callback(
        Output("data-product-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Input("product-delete-confirm", "submit_n_clicks"),
        State("pending-product-delete", "data"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def do_product_delete(n, pid, network_data, version):
        if not pid:
            return no_update, no_update
        network = _load(network_data)
        if network is None:
            return _err("No network."), no_update
        try:
            _strip_activities(network, "product_id", pid)
            NetworkManager(network).remove_product(pid)
            NetworkStorage().save(network)
            return _ok("Product deleted."), (version or 0) + 1
        except Exception as e:
            return _err(str(e)), no_update

    @app.callback(
        Output("data-period-status", "children", allow_duplicate=True),
        Output("data-version", "data", allow_duplicate=True),
        Input("period-delete-confirm", "submit_n_clicks"),
        State("pending-period-delete", "data"),
        State("current-network", "data"),
        State("data-version", "data"),
        prevent_initial_call=True,
    )
    def do_period_delete(n, pid, network_data, version):
        if not pid:
            return no_update, no_update
        network = _load(network_data)
        if network is None:
            return _err("No network."), no_update
        try:
            NetworkManager(network).remove_period(pid)
            NetworkStorage().save(network)
            return _ok("Period deleted."), (version or 0) + 1
        except Exception as e:
            return _err(str(e)), no_update

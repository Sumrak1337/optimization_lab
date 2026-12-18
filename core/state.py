from uuid import uuid4


def new_id():
    return uuid4().hex[:12]


def empty_network(name="Untitled Network"):
    return {"name": name, "nodes": [], "edges": []}


def empty_sets():
    return {"products": [], "periods": []}


def empty_activities():
    return {"supply": [], "demand": [], "transport": []}


def graph_elements(network):
    import math
    elements = []
    nodes = network.get("nodes", [])
    n = len(nodes)
    for i, node in enumerate(nodes):
        x = node.get("x")
        y = node.get("y")
        if x is None or y is None:
            angle = 2 * math.pi * i / max(n, 1)
            r = max(180, n * 40)
            x, y = r * math.cos(angle), r * math.sin(angle)
        elements.append({
            "data": {"id": node["node_id"], "label": node.get("name", node["node_id"])},
            "position": {"x": x, "y": y},
        })
    for e in network.get("edges", []):
        elements.append({
            "data": {"id": e["edge_id"], "source": e["from_node_id"], "target": e["to_node_id"]}
        })
    return elements


def act_key(kind, a):
    if kind == "transport":
        return "|".join([kind, a["product_id"], a["from_node_id"], a["to_node_id"], a["period_id"]])
    return "|".join([kind, a["product_id"], a["node_id"], a["period_id"]])


def parse_key(key):
    p = key.split("|")
    if p[0] == "transport":
        return p[0], p[1], p[2], p[3], p[4]
    return p[0], p[1], p[2], None, p[3]


def find_activity(activities, kind, product_id, n1, n2, period_id):
    for a in activities.get(kind, []):
        if kind == "transport":
            if (a["product_id"] == product_id and a["from_node_id"] == n1
                    and a["to_node_id"] == n2 and a["period_id"] == period_id):
                return a
        else:
            if a["product_id"] == product_id and a["node_id"] == n1 and a["period_id"] == period_id:
                return a
    return None


def model_input(activities, period_id):
    def sel(kind):
        return [a for a in activities.get(kind, []) if a.get("period_id") == period_id]

    return {
        "supply": [
            {"product_id": a["product_id"], "node_id": a["node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "cost": float(a["cost"])}
            for a in sel("supply")
        ],
        "demand": [
            {"product_id": a["product_id"], "node_id": a["node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "price": float(a["price"])}
            for a in sel("demand")
        ],
        "transport": [
            {"product_id": a["product_id"], "from_node_id": a["from_node_id"], "to_node_id": a["to_node_id"],
             "min": float(a["min"]), "max": float(a["max"]), "cost": float(a["cost"])}
            for a in sel("transport")
        ],
    }

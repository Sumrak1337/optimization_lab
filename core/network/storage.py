import os
import re
import json
import tempfile
import threading

_LOCK = threading.RLock()
DEFAULT_DIR = os.path.join("data", "networks")


def _slug(name):
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()) or "network"


def save_bundle(directory, network, sets, activities):
    with _LOCK:
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(directory, _slug(network.get("name", "network")) + ".json")
        payload = {"network": network, "sets": sets, "activities": activities}
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        return path


def load_bundle(directory, filename):
    with _LOCK:
        path = os.path.join(directory, filename)
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        return payload["network"], payload["sets"], payload["activities"]


def list_bundles(directory):
    if not os.path.isdir(directory):
        return []
    out = []
    for fn in sorted(os.listdir(directory)):
        if fn.endswith(".json"):
            try:
                with open(os.path.join(directory, fn), "r", encoding="utf-8") as f:
                    name = json.load(f)["network"].get("name", fn)
                out.append({"label": name, "value": fn})
            except Exception:
                continue
    return out

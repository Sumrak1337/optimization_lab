
import math

from core.network.models import Network


class ActivityManager:
    def __init__(self, network: Network):
        if not isinstance(network, Network):
            raise TypeError("Expected a Network instance.")

        self.network = network
        self.activities = network.activities

    # -------------------------
    # Общие вспомогательные методы
    # -------------------------

    def _validate_product(self, product_id: str):
        if product_id not in self.network.products:
            raise ValueError(f"Product '{product_id}' does not exist.")

    def _validate_node(self, node_id: str):
        if node_id not in self.network.nodes:
            raise ValueError(f"Node '{node_id}' does not exist.")

    def _validate_period(self, period_id):
        if period_id is not None and period_id not in self.network.periods:
            raise ValueError(f"Period '{period_id}' does not exist.")

    @staticmethod
    def _validate_values(min_value, max_value, amount):
        for name, value in {
            "min": min_value,
            "max": max_value,
            "amount": amount,
        }.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} must be a number.")

            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite.")

        if min_value < 0 or max_value < 0:
            raise ValueError("Minimum and maximum must be non-negative.")

        if min_value > max_value:
            raise ValueError("Minimum cannot exceed maximum.")

    def _validate_activity(self, activity, required_fields):
        if not isinstance(activity, dict):
            raise TypeError("Activity must be a dictionary.")

        missing = required_fields - activity.keys()

        if missing:
            raise ValueError(f"Missing activity fields: {missing}")

    @staticmethod
    def _find_activity(collection, key_fields, key_values):
        for activity in collection:
            if all(activity.get(field) == value
                   for field, value in zip(key_fields, key_values)):
                return activity

        raise KeyError("Activity not found.")

    @staticmethod
    def _check_unique(collection, key_fields, key_values):
        for activity in collection:
            if all(activity.get(field) == value
                   for field, value in zip(key_fields, key_values)):
                raise ValueError("This activity already exists.")

    @staticmethod
    def _validate_updates(updates, allowed_fields):
        invalid = set(updates) - allowed_fields

        if invalid:
            raise ValueError(f"Invalid fields: {invalid}")

    # -------------------------
    # SUPPLY
    # -------------------------

    def add_supply(self, product_id, node_id, min, max, cost, period_id=None):
        self._validate_product(product_id)
        self._validate_node(node_id)
        self._validate_period(period_id)
        self._validate_values(min, max, cost)

        collection = self.activities.supply
        keys = ("product_id", "node_id", "period_id")
        values = (product_id, node_id, period_id)

        self._check_unique(collection, keys, values)

        activity = {
            "product_id": product_id,
            "node_id": node_id,
            "min": min,
            "max": max,
            "cost": cost,
            "period_id": period_id,
        }

        collection.append(activity)
        return activity

    def get_supply(self, product_id, node_id, period_id=None):
        return self._find_activity(
            self.activities.supply,
            ("product_id", "node_id", "period_id"),
            (product_id, node_id, period_id),
        )

    def update_supply(self, product_id, node_id, period_id=None, **updates):
        activity = self.get_supply(product_id, node_id, period_id)

        self._validate_updates(
            updates,
            {"min", "max", "cost"},
        )

        new_values = {
            "min": updates.get("min", activity["min"]),
            "max": updates.get("max", activity["max"]),
            "cost": updates.get("cost", activity["cost"]),
        }

        self._validate_values(new_values["min"], new_values["max"], new_values["cost"])

        activity.update(new_values)
        return activity

    def remove_supply(self, product_id, node_id, period_id=None):
        activity = self.get_supply(product_id, node_id, period_id)
        self.activities.supply.remove(activity)

    # -------------------------
    # DEMAND
    # -------------------------

    def add_demand(self, product_id, node_id, min, max, price, period_id=None):
        self._validate_product(product_id)
        self._validate_node(node_id)
        self._validate_period(period_id)
        self._validate_values(min, max, price)

        collection = self.activities.demand
        keys = ("product_id", "node_id", "period_id")
        values = (product_id, node_id, period_id)

        self._check_unique(collection, keys, values)

        activity = {
            "product_id": product_id,
            "node_id": node_id,
            "min": min,
            "max": max,
            "price": price,
            "period_id": period_id,
        }

        collection.append(activity)
        return activity

    def get_demand(self, product_id, node_id, period_id=None):
        return self._find_activity(
            self.activities.demand,
            ("product_id", "node_id", "period_id"),
            (product_id, node_id, period_id),
        )

    def update_demand(self, product_id, node_id, period_id=None, **updates):
        activity = self.get_demand(product_id, node_id, period_id)

        self._validate_updates(
            updates,
            {"min", "max", "price"},
        )

        new_values = {
            "min": updates.get("min", activity["min"]),
            "max": updates.get("max", activity["max"]),
            "price": updates.get("price", activity["price"]),
        }

        self._validate_values(new_values["min"], new_values["max"], new_values["price"])

        activity.update(new_values)
        return activity

    def remove_demand(self, product_id, node_id, period_id=None):
        activity = self.get_demand(product_id, node_id, period_id)
        self.activities.demand.remove(activity)

    # -------------------------
    # TRANSPORT
    # -------------------------

    def add_transport(
        self,
        product_id,
        source_node_id,
        target_node_id,
        min,
        max,
        cost,
        period_id=None,
    ):
        self._validate_product(product_id)
        self._validate_node(source_node_id)
        self._validate_node(target_node_id)
        self._validate_period(period_id)

        if source_node_id == target_node_id:
            raise ValueError("Transport endpoints cannot be identical.")

        self._validate_values(min, max, cost)

        # Проверяем наличие соответствующей связи в сети.
        edge_exists = any(
            edge.source_node_id == source_node_id
            and edge.target_node_id == target_node_id
            and edge.enabled
            for edge in self.network.edges.values()
        )

        if not edge_exists:
            raise ValueError(
                "No enabled edge exists between these nodes."
            )

        collection = self.activities.transport
        keys = ("product_id", "source_node_id", "target_node_id", "period_id")
        values = (product_id, source_node_id, target_node_id, period_id)

        self._check_unique(collection, keys, values)

        activity = {
            "product_id": product_id,
            "source_node_id": source_node_id,
            "target_node_id": target_node_id,
            "period_id": period_id,
            "min": min,
            "max": max,
            "cost": cost,
        }

        collection.append(activity)
        return activity

    def get_transport(
        self,
        product_id,
        source_node_id,
        target_node_id,
        period_id=None,
    ):
        return self._find_activity(
            self.activities.transport,
            ("product_id", "source_node_id", "target_node_id", "period_id"),
            (product_id, source_node_id, target_node_id, period_id),
        )

    def update_transport(
        self,
        product_id,
        source_node_id,
        target_node_id,
        period_id=None,
        **updates,
    ):
        activity = self.get_transport(
            product_id,
            source_node_id,
            target_node_id,
            period_id,
        )

        self._validate_updates(
            updates,
            {"min", "max", "cost"},
        )

        new_values = {
            "min": updates.get("min", activity["min"]),
            "max": updates.get("max", activity["max"]),
            "cost": updates.get("cost", activity["cost"]),
        }

        self._validate_values(new_values["min"], new_values["max"], new_values["cost"])

        activity.update(new_values)
        return activity

    def remove_transport(
        self,
        product_id,
        source_node_id,
        target_node_id,
        period_id=None,
    ):
        activity = self.get_transport(
            product_id,
            source_node_id,
            target_node_id,
            period_id
        )

        self.activities.transport.remove(activity)

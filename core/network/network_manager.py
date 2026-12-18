
from typing import Any

from core.network.models import (
    Network,
    Node,
    Edge,
    Product,
    Period,
)


class NetworkManager:
    """
    Manages creation and modification of an economic network.

    Each manager instance works with one network.
    """

    def __init__(self, network: Network):
        self.network = network

    # --------------------------------------------------
    # NETWORK
    # --------------------------------------------------

    @staticmethod
    def create_network(
        name: str,
        owner_id: str | None = None,
    ) -> Network:
        """Create a new empty network."""
        if not name or not name.strip():
            raise ValueError("Network name cannot be empty.")

        return Network(
            name=name.strip(),
            owner_id=owner_id,
        )

    # --------------------------------------------------
    # NODES
    # --------------------------------------------------

    def add_node(
        self,
        name: str,
        **kwargs: Any,
    ) -> Node:
        """Create and add a node to the network."""
        if not name or not name.strip():
            raise ValueError("Node name cannot be empty.")

        node = Node(
            name=name.strip(),
            **kwargs,
        )

        self.network.nodes[node.id] = node

        return node

    def update_node(
        self,
        node_id: str,
        **updates: Any,
    ) -> Node:
        """Update an existing node."""
        node = self.get_node(node_id)

        allowed_fields = {
            "name",
            "activities",
            "product_ids",
            "parameters",
            "position",
        }

        for field_name, value in updates.items():
            if field_name not in allowed_fields:
                raise ValueError(
                    f"Field '{field_name}' cannot be updated."
                )

            if field_name in {"name"}:
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        f"Field '{field_name}' cannot be empty."
                    )
                value = value.strip()

            if field_name == "product_ids":
                self._validate_product_ids(value)

            setattr(node, field_name, value)

        return node

    def remove_node(self, node_id: str) -> None:
        """Remove node and all dependent network objects."""

        self.get_node(node_id)

        # Удаляем связанные дуги
        connected_edges = [
            edge_id
            for edge_id, edge in self.network.edges.items()
            if (
                    edge.source_node_id == node_id
                    or edge.target_node_id == node_id
            )
        ]

        for edge_id in connected_edges:
            self.remove_edge(edge_id)

        # Удаляем Supply
        self.network.activities.supply = [
            activity
            for activity in self.network.activities.supply
            if activity["node_id"] != node_id
        ]

        # Удаляем Demand
        self.network.activities.demand = [
            activity
            for activity in self.network.activities.demand
            if activity["node_id"] != node_id
        ]

        # Удаляем Transport
        self.network.activities.transport = [
            activity
            for activity in self.network.activities.transport
            if (
                    activity["source_node_id"] != node_id
                    and activity["target_node_id"] != node_id
            )
        ]

        # Удаляем сам узел
        del self.network.nodes[node_id]

    def get_node(self, node_id: str) -> Node:
        """Return a node by its ID."""
        if node_id not in self.network.nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")

        return self.network.nodes[node_id]

    # --------------------------------------------------
    # EDGES
    # --------------------------------------------------

    def add_edge(
        self,
        source_node_id: str,
        target_node_id: str,
        **kwargs: Any,
    ) -> Edge:
        """Create and add a connection between two nodes."""
        # Check that both nodes exist
        self.get_node(source_node_id)
        self.get_node(target_node_id)

        # Prevent self-connections
        if source_node_id == target_node_id:
            raise ValueError("A node cannot be connected to itself.")

        # Prevent duplicate directed edges
        for edge in self.network.edges.values():
            if (
                    edge.source_node_id == source_node_id
                    and edge.target_node_id == target_node_id
            ):
                raise ValueError(
                    "A connection between these nodes already exists."
                )

        # Create edge
        edge = Edge(
            source_node_id=source_node_id,
            target_node_id=target_node_id,
            **kwargs,
        )

        self.network.edges[edge.id] = edge

        return edge

    def update_edge(
        self,
        edge_id: str,
        **updates: Any,
    ) -> Edge:
        """Update an existing edge."""
        edge = self.get_edge(edge_id)

        allowed_fields = {
            "source_node_id",
            "target_node_id",
            "product_ids",
            "parameters",
            "enabled",
        }

        # Reject unsupported fields
        for field_name in updates:
            if field_name not in allowed_fields:
                raise ValueError(
                    f"Field '{field_name}' cannot be updated."
                )

        new_source = updates.get(
            "source_node_id",
            edge.source_node_id,
        )
        new_target = updates.get(
            "target_node_id",
            edge.target_node_id,
        )

        # Validate new endpoints
        self.get_node(new_source)
        self.get_node(new_target)

        if new_source == new_target:
            raise ValueError("A node cannot be connected to itself.")

        # Check for duplicate connection
        for other_edge in self.network.edges.values():
            if other_edge.id == edge_id:
                continue

            if (
                    other_edge.source_node_id == new_source
                    and other_edge.target_node_id == new_target
            ):
                raise ValueError(
                    "A connection between these nodes already exists."
                )

        if "enabled" in updates and not isinstance(
                updates["enabled"], bool
        ):
            raise ValueError("'enabled' must be a boolean.")

        # Apply changes
        for field_name, value in updates.items():
            if field_name == "product_ids":
                self._validate_product_ids(value)
            setattr(edge, field_name, value)

        return edge

    def remove_edge(self, edge_id: str) -> None:
        """Remove edge and dependent transport activities."""

        edge = self.get_edge(edge_id)

        source_node_id = edge.source_node_id
        target_node_id = edge.target_node_id

        # Удаляем связанные транспортные активности
        self.network.activities.transport = [
            activity
            for activity in self.network.activities.transport
            if not (
                    activity["source_node_id"] == source_node_id
                    and activity["target_node_id"] == target_node_id
            )
        ]

        del self.network.edges[edge_id]

    def get_edge(self, edge_id: str) -> Edge:
        """Return an edge by its ID."""
        if edge_id not in self.network.edges:
            raise KeyError(f"Edge '{edge_id}' does not exist.")

        return self.network.edges[edge_id]

    # --------------------------------------------------
    # PRODUCTS
    # --------------------------------------------------

    def add_product(
            self,
            name: str,
            unit: str = "unit",
            **kwargs: Any,
    ) -> Product:
        """Create and add a product to the network."""

        if not name or not name.strip():
            raise ValueError("Product name cannot be empty.")

        if not unit or not unit.strip():
            raise ValueError("Product unit cannot be empty.")

        # Проверка уникальности названия
        for product in self.network.products.values():
            if product.name.casefold() == name.strip().casefold():
                raise ValueError(
                    f"Product '{name}' already exists."
                )

        product = Product(
            name=name.strip(),
            unit=unit.strip(),
            **kwargs,
        )

        self.network.products[product.id] = product

        return product

    def update_product(
        self,
        product_id: str,
        **updates: Any,
    ) -> Product:
        """Update an existing product."""
        product = self.get_product(product_id)

        allowed_fields = {
            "name",
            "unit",
            "parameters",
        }

        for field_name, value in updates.items():

            if field_name not in allowed_fields:
                raise ValueError(
                    f"Field '{field_name}' cannot be updated."
                )

            if field_name in {"name", "unit"}:
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        f"Field '{field_name}' cannot be empty."
                    )
                value = value.strip()

            if field_name == "parameters":
                if not isinstance(value, dict):
                    raise ValueError(
                        "Product parameters must be a dictionary."
                    )

            setattr(product, field_name, value)

        # Check name uniqueness after update
        for other_product in self.network.products.values():
            if other_product.id == product_id:
                continue

            if other_product.name.casefold() == product.name.casefold():
                raise ValueError(
                    f"Product '{product.name}' already exists."
                )

        return product


    def remove_product(self, product_id: str) -> None:
        """Remove a product and its references in nodes and edges."""
        self.get_product(product_id)

        # Remove product references from all nodes
        for node in self.network.nodes.values():
            if product_id in node.product_ids:
                node.product_ids.remove(product_id)

        # Remove product references from all edges
        for edge in self.network.edges.values():
            if product_id in edge.product_ids:
                edge.product_ids.remove(product_id)

        # Remove product from network catalog
        del self.network.products[product_id]

    def get_product(self, product_id: str) -> Product:
        """Return a product by its ID."""
        if product_id not in self.network.products:
            raise KeyError(
                f"Product '{product_id}' does not exist."
            )

        return self.network.products[product_id]

    def add_period(self, name: str, **kwargs: Any) -> Period:
        """Create and add a planning period to the network."""
        if not name or not name.strip():
            raise ValueError("Period name cannot be empty.")

        for period in self.network.periods.values():
            if period.name.casefold() == name.strip().casefold():
                raise ValueError(f"Period '{name}' already exists.")

        period = Period(name=name.strip(), **kwargs)
        self.network.periods[period.id] = period
        return period

    def update_period(self, period_id: str, **updates: Any) -> Period:
        """Update an existing period."""
        period = self.get_period(period_id)
        allowed_fields = {"name", "parameters"}

        for field_name, value in updates.items():
            if field_name not in allowed_fields:
                raise ValueError(f"Field '{field_name}' cannot be updated.")
            if field_name == "name":
                if not isinstance(value, str) or not value.strip():
                    raise ValueError("Period name cannot be empty.")
                value = value.strip()
            if field_name == "parameters" and not isinstance(value, dict):
                raise ValueError("Period parameters must be a dictionary.")
            setattr(period, field_name, value)

        for other in self.network.periods.values():
            if other.id != period_id and other.name.casefold() == period.name.casefold():
                raise ValueError(f"Period '{period.name}' already exists.")

        return period

    def remove_period(self, period_id: str) -> None:
        """Remove a period and its linked activities from the network."""
        self.get_period(period_id)

        for collection in (
            self.network.activities.supply,
            self.network.activities.demand,
            self.network.activities.transport,
        ):
            collection[:] = [
                activity for activity in collection
                if activity.get("period_id") != period_id
            ]

        del self.network.periods[period_id]

    def get_period(self, period_id: str) -> Period:
        """Return a period by its ID."""
        if period_id not in self.network.periods:
            raise KeyError(f"Period '{period_id}' does not exist.")
        return self.network.periods[period_id]

    def _validate_product_ids(
            self,
            product_ids: list[str],
    ) -> None:
        """Check that all referenced products exist."""

        if not isinstance(product_ids, list):
            raise TypeError("product_ids must be a list.")

        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate product IDs are not allowed.")

        for product_id in product_ids:
            self.get_product(product_id)

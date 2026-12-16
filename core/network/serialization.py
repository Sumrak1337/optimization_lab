from dataclasses import asdict

from core.network.models import Network, Node, Edge, Product, NetworkActivities, Period


class NetworkSerializer:
    """Serialize and deserialize network objects."""

    @staticmethod
    def to_dict(network: Network) -> dict:
        """Convert a Network object into a plain Python dictionary."""
        if not isinstance(network, Network):
            raise TypeError("Expected a Network object.")

        return asdict(network)

    @staticmethod
    def from_dict(data: dict) -> Network:
        if not isinstance(data, dict):
            raise TypeError("Network data must be a dictionary.")

        required_fields = {
            "name",
            "owner_id",
            "id",
            "nodes",
            "edges",
            # "periods", # TODO: add later
            "products",
        }

        missing_fields = required_fields - data.keys()

        if missing_fields:
            raise ValueError(
                f"Missing required fields: {missing_fields}"
            )

        nodes = {
            node_id: Node(**node_data)
            for node_id, node_data in data["nodes"].items()
        }

        edges = {
            edge_id: Edge(**edge_data)
            for edge_id, edge_data in data["edges"].items()
        }

        products = {
            product_id: Product(**product_data)
            for product_id, product_data in data["products"].items()
        }
        periods = {
            period_id: Period(**period_data)
            for period_id, period_data in data.get("periods", {}).items()
        }

        activities_data = data.get("activities", {})

        activities = NetworkActivities(
            supply=activities_data.get("supply", []),
            demand=activities_data.get("demand", []),
            transport=activities_data.get("transport", []),
        )

        return Network(
            name=data["name"],
            owner_id=data["owner_id"],
            id=data["id"],
            nodes=nodes,
            edges=edges,
            products=products,
            periods=periods,
            activities=activities,
        )

from dataclasses import asdict

from core.network.models import Network, Node, Edge, Product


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
        """Restore a Network object from a dictionary."""
        if not isinstance(data, dict):
            raise TypeError("Expected a dictionary.")

        required_fields = {
            "name",
            "owner_id",
            "id",
            "nodes",
            "edges",
            "products",
        }

        missing_fields = required_fields - data.keys()

        if missing_fields:
            raise ValueError(
                f"Missing network fields: {missing_fields}"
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

        return Network(
            name=data["name"],
            owner_id=data["owner_id"],
            id=data["id"],
            nodes=nodes,
            edges=edges,
            products=products,
        )
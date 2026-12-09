
import json
from pathlib import Path

from core.network.models import Network
from core.network.serialization import NetworkSerializer


class NetworkStorage:
    """Save and load networks as JSON files."""

    def __init__(self, storage_dir: str = "data/networks"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, network: Network) -> Path:
        """Save a network to a JSON file."""
        if not isinstance(network, Network):
            raise TypeError("Expected a Network object.")

        file_path = self.storage_dir / f"{network.id}.json"

        network_dict = NetworkSerializer.to_dict(network)

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(
                network_dict,
                file,
                ensure_ascii=False,
                indent=4,
            )

        return file_path

    def load(self, network_id: str) -> Network:
        """Load a network from a JSON file."""
        if not network_id or Path(network_id).name != network_id:
            raise ValueError("Invalid network ID.")

        file_path = self.storage_dir / f"{network_id}.json"

        if not file_path.exists():
            raise FileNotFoundError(
                f"Network '{network_id}' was not found."
            )

        with file_path.open("r", encoding="utf-8") as file:
            network_dict = json.load(file)

        network = NetworkSerializer.from_dict(network_dict)

        if network.id != network_id:
            raise ValueError("Network ID does not match file name.")

        return network

    def delete(self, network_id: str) -> None:
        """Delete a network file."""
        if not network_id or Path(network_id).name != network_id:
            raise ValueError("Invalid network ID.")

        file_path = self.storage_dir / f"{network_id}.json"

        if not file_path.exists():
            raise FileNotFoundError(
                f"Network '{network_id}' was not found."
            )

        file_path.unlink()
    
    def list_networks(self) -> list[dict]:
        """
        Возвращает список всех сохранённых сетей
        с краткой информацией о каждой сети.
        """

        networks = []

        for file_path in self.storage_dir.glob("*.json"):
            network = self.load(file_path.stem)

            networks.append(
                {
                    "id": network.id,
                    "name": network.name,
                    "node_count": len(network.nodes),
                    "edge_count": len(network.edges),
                    "modified_at": file_path.stat().st_mtime,
                }
            )

        # Сначала показываем недавно изменённые сети
        networks.sort(
            key=lambda item: item["modified_at"],
            reverse=True,
        )

        return networks


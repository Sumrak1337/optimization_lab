from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


def generate_id() -> str:
    """Generate a unique object identifier."""
    return str(uuid4())


@dataclass
class Product:
    """Product or material flowing through the network."""
    name: str
    unit: str = "unit"
    id: str = field(default_factory=generate_id)
    parameters: dict[str, Any] = field(default_factory=dict)

@dataclass
class Period:
    name: str
    unit: str = "unit"
    id: str = field(default_factory=generate_id)
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class Node:
    """Economic or logistical entity in the network."""
    name: str

    id: str = field(default_factory=generate_id)
    activities: list[str] = field(default_factory=list)
    product_ids: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)

    position: dict[str, float] = field(default_factory=dict)


@dataclass
class Edge:
    """Connection between two nodes."""
    source_node_id: str
    target_node_id: str

    id: str = field(default_factory=generate_id)
    product_ids: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True

@dataclass
class NetworkActivities:
    supply: list[dict] = field(default_factory=list)
    demand: list[dict] = field(default_factory=list)
    transport: list[dict] = field(default_factory=list)


@dataclass
class Network:
    """Complete economic and logistical network."""
    name: str
    owner_id: str | None = None

    id: str = field(default_factory=generate_id)

    nodes: dict[str, Node] = field(default_factory=dict)
    edges: dict[str, Edge] = field(default_factory=dict)
    products: dict[str, Product] = field(default_factory=dict)
    periods: dict[str, Period] = field(default_factory=dict)
    activities: NetworkActivities = field(default_factory=NetworkActivities)


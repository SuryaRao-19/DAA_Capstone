"""
models.py - Core Domain Data Models for Mini-Courier Planner
Defines data structures for Parcels, Delivery Points, Vehicle Configs, and Trip Results.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
import json


@dataclass
class Parcel:
    """
    Represents a parcel to be scheduled, packed, and delivered.
    
    Attributes:
        parcel_id: Unique identifier for the parcel (e.g., 'PKG-001')
        customer_name: Name of the recipient
        destination: Node name/ID in the delivery graph (e.g., 'CyberHub')
        weight: Weight of parcel in kilograms (integer or rounded for knapsack)
        volume: Volume in cubic decimeters / liters (optional extra constraint)
        priority_level: Priority tier: 'CRITICAL' (4), 'HIGH' (3), 'MEDIUM' (2), 'LOW' (1)
        deadline_hours: Delivery deadline in hours from dispatch (e.g., 2.0 = within 2 hours)
        item_value: Value in INR/USD or calculated utility score
        composite_score: Calculated priority score combining deadline, tier, and value
    """
    parcel_id: str
    customer_name: str
    destination: str
    weight: int
    volume: int = 1
    priority_level: str = "MEDIUM"
    deadline_hours: float = 4.0
    item_value: int = 100
    composite_score: float = 0.0

    PRIORITY_WEIGHTS = {
        "CRITICAL": 1000,
        "HIGH": 500,
        "MEDIUM": 200,
        "LOW": 50
    }

    def __post_init__(self):
        # Calculate a realistic composite utility score if not provided
        if self.composite_score == 0.0:
            tier_score = self.PRIORITY_WEIGHTS.get(self.priority_level.upper(), 100)
            # Urgency multiplier: tighter deadline gives higher score
            # Deadline factor ranges from e.g. 1/1 = 1.0 to 1/8 = 0.125
            urgency_factor = max(0.1, 10.0 / max(0.5, self.deadline_hours))
            self.composite_score = round(tier_score + (self.item_value * 0.1) + (urgency_factor * 20), 2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "parcel_id": self.parcel_id,
            "customer_name": self.customer_name,
            "destination": self.destination,
            "weight": self.weight,
            "volume": self.volume,
            "priority_level": self.priority_level,
            "deadline_hours": self.deadline_hours,
            "item_value": self.item_value,
            "composite_score": self.composite_score
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Parcel":
        return cls(
            parcel_id=data["parcel_id"],
            customer_name=data.get("customer_name", "Unknown"),
            destination=data["destination"],
            weight=int(data["weight"]),
            volume=int(data.get("volume", 1)),
            priority_level=data.get("priority_level", "MEDIUM"),
            deadline_hours=float(data.get("deadline_hours", 4.0)),
            item_value=int(data.get("item_value", 100)),
            composite_score=float(data.get("composite_score", 0.0))
        )


@dataclass
class DeliveryPoint:
    """
    Represents a physical location node in the courier road network.
    
    Attributes:
        node_id: Identifier (e.g., 'DEPOT', 'CyberHub', 'KRMU')
        name: Full readable location name
        coordinates: (x, y) coordinates for distance calculations or map plotting
        address: Physical street/sector address
    """
    node_id: str
    name: str
    coordinates: Tuple[float, float] = (0.0, 0.0)
    address: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "name": self.name,
            "coordinates": list(self.coordinates),
            "address": self.address
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DeliveryPoint":
        coords = tuple(data.get("coordinates", [0.0, 0.0]))
        return cls(
            node_id=data["node_id"],
            name=data.get("name", data["node_id"]),
            coordinates=(float(coords[0]), float(coords[1])),
            address=data.get("address", "")
        )


@dataclass
class Vehicle:
    """
    Represents a courier delivery vehicle (e.g., delivery van or cargo bike).
    """
    vehicle_id: str = "VAN-01"
    name: str = "Standard Delivery Van"
    max_weight_capacity: int = 50   # in kg
    max_volume_capacity: int = 100  # in liters
    avg_speed_kmh: float = 30.0     # for travel time estimation


@dataclass
class PackingPlan:
    """
    Result of the Knapsack box filling optimization.
    """
    selected_parcels: List[Parcel] = field(default_factory=list)
    unselected_parcels: List[Parcel] = field(default_factory=list)
    total_weight: int = 0
    max_capacity: int = 0
    total_value_score: float = 0.0
    utilization_percentage: float = 0.0
    dp_table_snippet: Optional[List[List[int]]] = None
    execution_time_ms: float = 0.0


@dataclass
class DeliveryRoute:
    """
    Result of the Route Maker and TSP optimization.
    """
    depot_node: str
    stop_sequence: List[str] = field(default_factory=list) # e.g. ['DEPOT', 'LocA', 'LocB', 'DEPOT']
    total_distance_km: float = 0.0
    estimated_time_mins: float = 0.0
    leg_details: List[Dict[str, Any]] = field(default_factory=list)
    algorithm_used: str = "Nearest-Neighbor + 2-Opt"
    execution_time_ms: float = 0.0

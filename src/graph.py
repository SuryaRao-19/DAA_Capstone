"""
graph.py - Delivery Road Network Graph and Dijkstra's Algorithm
Implements adjacency list graph, bidirectional edges, min-heap Dijkstra's Algorithm,
path reconstruction, and all-pairs shortest paths calculation.
"""

import heapq
import random
import time
from typing import Dict, List, Tuple, Optional, Any, Set
from src.models import DeliveryPoint


class DeliveryNetwork:
    """
    Represents the physical road network of delivery points and road connections.
    Uses an Adjacency List for space efficiency O(V + E).
    Supports dynamic traffic congestion multipliers and road closures.
    """

    def __init__(self):
        # node_id -> DeliveryPoint
        self.nodes: Dict[str, DeliveryPoint] = {}
        # node_id -> List of (neighbor_node_id, distance_km, travel_time_mins)
        self.adj: Dict[str, List[Tuple[str, float, float]]] = {}
        # Sorted edge pair (u, v) -> traffic multiplier (1.0 = clear)
        self.edge_multipliers: Dict[Tuple[str, str], float] = {}
        # Set of sorted edge pairs (u, v) that are temporarily blocked
        self.blocked_edges: Set[Tuple[str, str]] = set()

    @staticmethod
    def _edge_key(u: str, v: str) -> Tuple[str, str]:
        return (u, v) if u <= v else (v, u)

    def clone(self) -> "DeliveryNetwork":
        """Returns an independent copy of the network including traffic/blockages."""
        copied = DeliveryNetwork.from_dict(self.to_dict())
        copied.edge_multipliers = dict(self.edge_multipliers)
        copied.blocked_edges = set(self.blocked_edges)
        return copied

    def set_edge_traffic(
        self,
        u: str,
        v: str,
        multiplier: float = 1.0,
        blocked: bool = False
    ) -> None:
        """Applies a dynamic traffic congestion multiplier or road closure to an edge."""
        key = self._edge_key(u, v)
        if blocked:
            self.blocked_edges.add(key)
        else:
            self.blocked_edges.discard(key)
        self.edge_multipliers[key] = max(0.5, float(multiplier))

    def reset_traffic(self) -> None:
        """Clears all dynamic traffic multipliers and road blockages."""
        self.edge_multipliers.clear()
        self.blocked_edges.clear()

    def simulate_random_traffic(
        self,
        seed: Optional[int] = None,
        congestion_prob: float = 0.35,
        block_prob: float = 0.08,
        max_multiplier: float = 2.4
    ) -> List[Dict[str, Any]]:
        """
        Randomly applies realistic traffic congestion and occasional road closures.
        Returns a list of impacted edge summaries.
        """
        self.reset_traffic()
        rng = random.Random(seed)
        visited: Set[Tuple[str, str]] = set()
        events: List[Dict[str, Any]] = []

        for u in self.adj:
            for v, dist, _ in self.adj[u]:
                key = self._edge_key(u, v)
                if key in visited:
                    continue
                visited.add(key)

                roll = rng.random()
                if roll < block_prob:
                    # Only block if graph stays reasonably connected (u and v have >=2 edges)
                    if len(self.adj.get(u, [])) > 1 and len(self.adj.get(v, [])) > 1:
                        self.set_edge_traffic(u, v, multiplier=1.0, blocked=True)
                        events.append({
                            "u": key[0],
                            "v": key[1],
                            "status": "BLOCKED",
                            "multiplier": None,
                            "base_distance_km": dist
                        })
                elif roll < block_prob + congestion_prob:
                    mult = round(rng.uniform(1.25, max_multiplier), 2)
                    self.set_edge_traffic(u, v, multiplier=mult, blocked=False)
                    events.append({
                        "u": key[0],
                        "v": key[1],
                        "status": "CONGESTED",
                        "multiplier": mult,
                        "base_distance_km": dist
                    })
        return events

    def get_edge_state(self, u: str, v: str) -> Tuple[float, bool]:
        """Returns (traffic_multiplier, is_blocked) for an edge."""
        key = self._edge_key(u, v)
        return self.edge_multipliers.get(key, 1.0), (key in self.blocked_edges)

    def add_node(self, point: DeliveryPoint) -> None:
        """Adds a location node to the graph."""
        self.nodes[point.node_id] = point
        if point.node_id not in self.adj:
            self.adj[point.node_id] = []

    def add_edge(
        self,
        u: str,
        v: str,
        distance_km: float,
        travel_time_mins: Optional[float] = None,
        bidirectional: bool = True
    ) -> None:
        """
        Adds a weighted road connection between u and v.
        """
        if u not in self.nodes:
            self.add_node(DeliveryPoint(node_id=u, name=u))
        if v not in self.nodes:
            self.add_node(DeliveryPoint(node_id=v, name=v))

        if travel_time_mins is None:
            # Assume 30 km/h average city courier speed => 2 min per km
            travel_time_mins = round(distance_km * 2.0, 1)

        self.adj[u].append((v, float(distance_km), float(travel_time_mins)))
        if bidirectional:
            self.adj[v].append((u, float(distance_km), float(travel_time_mins)))

    def get_nodes(self) -> List[str]:
        return list(self.nodes.keys())

    def get_edge_count(self) -> int:
        return sum(len(neighbors) for neighbors in self.adj.values()) // 2

    # --------------------------------------------------------------------------
    # Dijkstra's Algorithm (Single Source Shortest Path)
    # --------------------------------------------------------------------------
    def dijkstra(
        self,
        start_node: str
    ) -> Tuple[Dict[str, float], Dict[str, Optional[str]], Dict[str, float]]:
        """
        Computes shortest path distances and predecessors from start_node to all nodes.
        Uses a Min-Heap priority queue.
        
        Time Complexity: O((V + E) log V)
        Space Complexity: O(V)
        
        Returns:
            distances: Dict[node, min_distance_km]
            predecessors: Dict[node, previous_node_in_path]
            times: Dict[node, min_travel_time_mins]
        """
        if start_node not in self.nodes:
            raise ValueError(f"Start node '{start_node}' does not exist in graph.")

        distances: Dict[str, float] = {node: float('inf') for node in self.nodes}
        times: Dict[str, float] = {node: float('inf') for node in self.nodes}
        predecessors: Dict[str, Optional[str]] = {node: None for node in self.nodes}

        distances[start_node] = 0.0
        times[start_node] = 0.0

        # Min-heap stores: (current_distance, current_node)
        pq: List[Tuple[float, str]] = [(0.0, start_node)]

        while pq:
            current_dist, u = heapq.heappop(pq)

            if current_dist > distances[u]:
                continue

            for v, weight, leg_time in self.adj.get(u, []):
                mult, is_blocked = self.get_edge_state(u, v)
                if is_blocked:
                    continue
                effective_weight = weight * mult
                new_dist = current_dist + effective_weight
                if new_dist < distances[v]:
                    distances[v] = round(new_dist, 3)
                    times[v] = round(times[u] + (leg_time * mult), 2)
                    predecessors[v] = u
                    heapq.heappush(pq, (distances[v], v))

        return distances, predecessors, times

    def reconstruct_path(
        self,
        predecessors: Dict[str, Optional[str]],
        target_node: str
    ) -> List[str]:
        """
        Reconstructs the node sequence from start_node to target_node using predecessor map.
        """
        path = []
        curr: Optional[str] = target_node
        while curr is not None:
            path.append(curr)
            curr = predecessors[curr]
        path.reverse()
        return path

    def get_shortest_path_between(
        self,
        u: str,
        v: str
    ) -> Tuple[float, float, List[str]]:
        """
        Returns (distance_km, time_mins, path_list) between node u and node v.
        """
        dists, preds, times = self.dijkstra(u)
        path = self.reconstruct_path(preds, v)
        return dists.get(v, float('inf')), times.get(v, float('inf')), path

    # --------------------------------------------------------------------------
    # All-Pairs Shortest Path (APSP) Distance Matrix
    # --------------------------------------------------------------------------
    def compute_distance_matrix(
        self,
        subset_nodes: Optional[List[str]] = None
    ) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, List[str]]]]:
        """
        Computes all-pairs shortest path matrix between a designated subset of nodes
        (e.g., depot + destinations of packed parcels).
        Runs Dijkstra |subset_nodes| times.
        
        Complexity: O(|subset| * (V + E) log V)
        """
        target_nodes = subset_nodes if subset_nodes is not None else self.get_nodes()
        dist_matrix: Dict[str, Dict[str, float]] = {}
        path_matrix: Dict[str, Dict[str, List[str]]] = {}

        for u in target_nodes:
            dists, preds, _ = self.dijkstra(u)
            dist_matrix[u] = {}
            path_matrix[u] = {}
            for v in target_nodes:
                dist_matrix[u][v] = dists.get(v, float('inf'))
                path_matrix[u][v] = self.reconstruct_path(preds, v)

        return dist_matrix, path_matrix

    def to_dict(self) -> Dict[str, Any]:
        """Serializes network to JSON-compatible dict."""
        edges = []
        visited_edges = set()
        for u in self.adj:
            for v, dist, t_min in self.adj[u]:
                edge_id = tuple(sorted([u, v]))
                if edge_id not in visited_edges:
                    visited_edges.add(edge_id)
                    edges.append({
                        "u": u,
                        "v": v,
                        "distance_km": dist,
                        "time_mins": t_min
                    })

        return {
            "nodes": [p.to_dict() for p in self.nodes.values()],
            "edges": edges
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DeliveryNetwork":
        """Builds network from dictionary."""
        net = cls()
        for node_data in data.get("nodes", []):
            net.add_node(DeliveryPoint.from_dict(node_data))
        for edge in data.get("edges", []):
            net.add_edge(
                u=edge["u"],
                v=edge["v"],
                distance_km=float(edge["distance_km"]),
                travel_time_mins=float(edge.get("time_mins", edge["distance_km"] * 2.0))
            )
        return net

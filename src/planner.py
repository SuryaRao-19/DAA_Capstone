"""
planner.py - End-to-End Integrated Mini-Courier Planner
Combines Sorting, 0/1 Knapsack DP, Dijkstra Shortest Paths, and TSP Route Optimization
into a unified workflow with structured logging, execution traces, and telemetry.
"""

import time
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

from src.models import Parcel, Vehicle, DeliveryPoint, PackingPlan, DeliveryRoute
from src.sorting import ParcelSorter
from src.knapsack import KnapsackOptimizer
from src.graph import DeliveryNetwork
from src.tsp_solver import TSPSolver


@dataclass
class PlannerExecutionReport:
    """
    Complete telemetry and result artifact for a Courier Planning run.
    """
    total_parcels_received: int
    parcels_sorted: List[Parcel]
    sorting_algorithm: str
    sorting_time_ms: float
    sorting_comparisons: int

    packing_plan: PackingPlan
    knapsack_time_ms: float

    selected_destinations: List[str]
    shortest_path_time_ms: float
    route_details: DeliveryRoute
    tsp_time_ms: float

    total_pipeline_time_ms: float
    phase_breakdown_percentages: Dict[str, float] = field(default_factory=dict)
    unreachable_destinations: List[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [
            "=" * 70,
            "MINI-COURIER PLANNER: EXECUTION SUMMARY REPORT",
            "=" * 70,
            f"1. INTAKE & PRIORITIZATION:",
            f"   - Total Parcels Evaluated: {self.total_parcels_received}",
            f"   - Algorithm Used:          {self.sorting_algorithm}",
            f"   - Comparisons:             {self.sorting_comparisons}",
            f"   - Sorting Latency:         {self.sorting_time_ms:.4f} ms",
            "",
            f"2. VEHICLE BOX FILLING (0/1 KNAPSACK DP):",
            f"   - Parcels Selected:        {len(self.packing_plan.selected_parcels)} / {self.total_parcels_received}",
            f"   - Loaded Weight / Cap:     {self.packing_plan.total_weight} kg / {self.packing_plan.max_capacity} kg ({self.packing_plan.utilization_percentage}% utilized)",
            f"   - Total Value/Priority:    {self.packing_plan.total_value_score}",
            f"   - Knapsack Latency:        {self.knapsack_time_ms:.4f} ms",
            "",
            f"3. GRAPH PROCESSING & ROUTE GENERATION:",
            f"   - Unique Stops To Visit:   {len(self.selected_destinations)} + Depot",
            f"   - Shortest Path Engine:    Dijkstra (Min-Heap APSP)",
            f"   - Route Sequence:          {' -> '.join(self.route_details.stop_sequence)}",
            f"   - Total Tour Distance:     {self.route_details.total_distance_km:.2f} km",
            f"   - Estimated Tour Duration: {self.route_details.estimated_time_mins:.1f} mins",
            f"   - Routing Latency:         {self.shortest_path_time_ms + self.tsp_time_ms:.4f} ms",
            "",
            f"4. OVERALL PIPELINE TELEMETRY:",
            f"   - Total End-to-End Time:   {self.total_pipeline_time_ms:.4f} ms",
            f"   - Breakdown: Sorting {self.phase_breakdown_percentages.get('Sorting', 0):.1f}%, "
            f"Knapsack {self.phase_breakdown_percentages.get('Knapsack', 0):.1f}%, "
            f"Graph/Dijkstra {self.phase_breakdown_percentages.get('Dijkstra', 0):.1f}%, "
            f"TSP {self.phase_breakdown_percentages.get('TSP', 0):.1f}%",
            "=" * 70
        ]
        return "\n".join(lines)


class MiniCourierPlanner:
    """
    Main orchestrator for the Mini-Courier Planner application.
    Integrates Sorting, Knapsack DP, Dijkstra Shortest Path, and TSP Optimization.
    """

    def __init__(
        self,
        network: DeliveryNetwork,
        depot_node: str = "DEPOT",
        vehicle: Optional[Vehicle] = None
    ):
        self.network = network
        self.depot_node = depot_node
        self.vehicle = vehicle or Vehicle()

        if self.depot_node not in self.network.nodes:
            # Register depot if not present
            self.network.add_node(DeliveryPoint(
                node_id=self.depot_node,
                name="Central Distribution Depot",
                coordinates=(0.0, 0.0),
                address="Sector 18 Hub, Gurugram"
            ))

    def plan_delivery_trip(
        self,
        parcels: List[Parcel],
        sorting_algorithm: str = "MergeSort",
        apply_2opt: bool = True,
        use_exact_tsp: bool = False
    ) -> PlannerExecutionReport:
        """
        Executes the full 4-stage pipeline:
        Stage 1: Prioritize & Sort parcels (MergeSort, QuickSort, or HeapSort).
        Stage 2: Optimal box filling via 0/1 Knapsack DP.
        Stage 3: Compute shortest-path distance matrix via Dijkstra.
        Stage 4: Generate optimal delivery route tour via Nearest-Neighbor + 2-Opt.
        """
        t_start_total = time.perf_counter()

        # ----------------------------------------------------------------------
        # STAGE 1: Sorting & Prioritization
        # ----------------------------------------------------------------------
        t0 = time.perf_counter()
        if sorting_algorithm.lower() == "mergesort":
            sorted_parcels, comparisons = ParcelSorter.merge_sort(parcels)
            algo_name = "MergeSort (Stable O(N log N))"
        elif sorting_algorithm.lower() == "quicksort":
            sorted_parcels, comparisons = ParcelSorter.quick_sort(parcels)
            algo_name = "QuickSort (Partitioning O(N log N))"
        elif sorting_algorithm.lower() == "heapsort":
            sorted_parcels, comparisons = ParcelSorter.heap_sort(parcels)
            algo_name = "HeapSort (In-place O(N log N))"
        else:
            sorted_parcels = sorted(parcels, key=ParcelSorter.default_deadline_key)
            comparisons = 0
            algo_name = "TimSort (Built-in)"
        t_sort_ms = (time.perf_counter() - t0) * 1000

        # ----------------------------------------------------------------------
        # STAGE 2: 0/1 Knapsack DP Box Filling
        # ----------------------------------------------------------------------
        t0 = time.perf_counter()
        # Feed sorted parcels into DP solver
        packing_plan = KnapsackOptimizer.solve_01_knapsack(
            parcels=sorted_parcels,
            capacity=self.vehicle.max_weight_capacity
        )
        t_knap_ms = (time.perf_counter() - t0) * 1000

        # ----------------------------------------------------------------------
        # STAGE 3: Graph Processing & Dijkstra's Algorithm
        # ----------------------------------------------------------------------
        t0 = time.perf_counter()
        # Extract unique destinations from selected parcels
        selected_destinations = sorted(list({p.destination for p in packing_plan.selected_parcels}))
        all_stops = [self.depot_node] + [d for d in selected_destinations if d != self.depot_node]

        # Compute APSP for all stops using Dijkstra
        dist_matrix, path_matrix = self.network.compute_distance_matrix(all_stops)
        unreachable_destinations = [
            d for d in selected_destinations
            if d != self.depot_node and dist_matrix.get(self.depot_node, {}).get(d, float('inf')) == float('inf')
        ]
        reachable_destinations = [d for d in selected_destinations if d not in unreachable_destinations]
        t_dijkstra_ms = (time.perf_counter() - t0) * 1000

        # ----------------------------------------------------------------------
        # STAGE 4: TSP Route Optimization (Nearest Neighbor + 2-Opt / Exact)
        # ----------------------------------------------------------------------
        t0 = time.perf_counter()
        route_details = TSPSolver.build_delivery_route(
            depot=self.depot_node,
            destinations=reachable_destinations,
            dist_matrix=dist_matrix,
            path_matrix=path_matrix,
            apply_2opt=apply_2opt,
            avg_speed_kmh=self.vehicle.avg_speed_kmh,
            use_exact_if_small=use_exact_tsp
        )
        t_tsp_ms = (time.perf_counter() - t0) * 1000

        t_total_ms = (time.perf_counter() - t_start_total) * 1000

        # Calculate percentages
        sum_components = max(1e-9, t_sort_ms + t_knap_ms + t_dijkstra_ms + t_tsp_ms)
        breakdowns = {
            "Sorting": round((t_sort_ms / sum_components) * 100.0, 2),
            "Knapsack": round((t_knap_ms / sum_components) * 100.0, 2),
            "Dijkstra": round((t_dijkstra_ms / sum_components) * 100.0, 2),
            "TSP": round((t_tsp_ms / sum_components) * 100.0, 2)
        }

        return PlannerExecutionReport(
            total_parcels_received=len(parcels),
            parcels_sorted=sorted_parcels,
            sorting_algorithm=algo_name,
            sorting_time_ms=round(t_sort_ms, 4),
            sorting_comparisons=comparisons,
            packing_plan=packing_plan,
            knapsack_time_ms=round(t_knap_ms, 4),
            selected_destinations=reachable_destinations,
            shortest_path_time_ms=round(t_dijkstra_ms, 4),
            route_details=route_details,
            tsp_time_ms=round(t_tsp_ms, 4),
            total_pipeline_time_ms=round(t_total_ms, 4),
            phase_breakdown_percentages=breakdowns,
            unreachable_destinations=unreachable_destinations
        )

    def plan_multi_trip_dispatch(
        self,
        parcels: List[Parcel],
        sorting_algorithm: str = "MergeSort",
        apply_2opt: bool = True,
        use_exact_tsp: bool = False,
        max_trips: int = 25
    ) -> List[PlannerExecutionReport]:
        """
        Simulates dynamic multi-wave courier dispatch until all packable parcels
        are delivered (excluding parcels exceeding max vehicle capacity).
        """
        reports: List[PlannerExecutionReport] = []
        remaining = [p for p in parcels if p.weight <= self.vehicle.max_weight_capacity]

        for _ in range(max_trips):
            if not remaining:
                break
            report = self.plan_delivery_trip(
                remaining,
                sorting_algorithm=sorting_algorithm,
                apply_2opt=apply_2opt,
                use_exact_tsp=use_exact_tsp
            )
            if not report.packing_plan.selected_parcels:
                break
            reports.append(report)
            remaining = report.packing_plan.unselected_parcels

        return reports

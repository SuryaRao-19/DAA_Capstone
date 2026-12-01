"""
tsp_solver.py - Traveling Salesperson Problem (TSP) Delivery Route Optimization
Implements:
1. Nearest-Neighbor Heuristic (Greedy O(V^2))
2. 2-Opt Local Search Improvement (O(V^2) heuristic tour refinement)
3. Brute-Force Exact TSP (O(V!) for benchmark validation on small V)
"""

import itertools
import time
from typing import List, Dict, Tuple, Any
from src.models import DeliveryRoute


class TSPSolver:
    """
    Optimizes the courier delivery route covering all selected customer destinations
    starting and ending at the central depot.
    """

    @classmethod
    def solve_nearest_neighbor(
        cls,
        depot: str,
        destinations: List[str],
        dist_matrix: Dict[str, Dict[str, float]]
    ) -> List[str]:
        """
        Constructive Greedy Heuristic:
        Starts at depot, repeatedly visits the nearest unvisited destination,
        and finally returns to the depot.
        
        Time Complexity: O(V^2)
        Space Complexity: O(V)
        """
        # Unique customer stops excluding depot
        unvisited = [d for d in set(destinations) if d != depot]
        tour = [depot]
        current = depot

        while unvisited:
            # Find closest unvisited node
            nearest = min(
                unvisited,
                key=lambda node: dist_matrix.get(current, {}).get(node, float('inf'))
            )
            tour.append(nearest)
            unvisited.remove(nearest)
            current = nearest

        # Complete cycle back to depot
        tour.append(depot)
        return tour

    @classmethod
    def calculate_tour_length(
        cls,
        tour: List[str],
        dist_matrix: Dict[str, Dict[str, float]]
    ) -> float:
        """Calculates total cycle distance in km."""
        total = 0.0
        for i in range(len(tour) - 1):
            u = tour[i]
            v = tour[i + 1]
            total += dist_matrix.get(u, {}).get(v, float('inf'))
        return round(total, 3)

    @classmethod
    def two_opt_optimize(
        cls,
        tour: List[str],
        dist_matrix: Dict[str, Dict[str, float]],
        max_iterations: int = 500
    ) -> Tuple[List[str], float, int]:
        """
        2-Opt Local Search:
        Exchanges pairs of edges to eliminate route crossings until no improving
        move exists (reaching a 2-optimal local minimum).
        
        Time Complexity: O(iterations * V^2)
        """
        best_tour = list(tour)
        best_len = cls.calculate_tour_length(best_tour, dist_matrix)
        improved = True
        iterations = 0

        while improved and iterations < max_iterations:
            improved = False
            iterations += 1
            n = len(best_tour)

            # i from 1 to n - 3, j from i + 1 to n - 2 (keeping endpoints fixed at depot)
            for i in range(1, n - 2):
                for j in range(i + 1, n - 1):
                    # Current edges: (i-1 -> i) and (j -> j+1)
                    # Candidate edges: (i-1 -> j) and (i -> j+1)
                    u1, v1 = best_tour[i - 1], best_tour[i]
                    u2, v2 = best_tour[j], best_tour[j + 1]

                    curr_dist = dist_matrix[u1][v1] + dist_matrix[u2][v2]
                    new_dist = dist_matrix[u1][u2] + dist_matrix[v1][v2]

                    if new_dist < curr_dist - 1e-6:
                        # Reverse tour segment from i to j
                        best_tour[i : j + 1] = reversed(best_tour[i : j + 1])
                        best_len = cls.calculate_tour_length(best_tour, dist_matrix)
                        improved = True
                        break
                if improved:
                    break

        return best_tour, best_len, iterations

    @classmethod
    def solve_exact_brute_force(
        cls,
        depot: str,
        destinations: List[str],
        dist_matrix: Dict[str, Dict[str, float]]
    ) -> Tuple[List[str], float]:
        """
        Solves TSP to exact global optimality by checking all (V-1)! permutations.
        Only practical for small stops (V <= 10).
        Used for verification and calculating approximation ratios!
        """
        unique_dest = [d for d in set(destinations) if d != depot]
        if not unique_dest:
            return [depot, depot], 0.0

        best_cost = float('inf')
        best_tour = []

        for perm in itertools.permutations(unique_dest):
            candidate_tour = [depot] + list(perm) + [depot]
            cost = cls.calculate_tour_length(candidate_tour, dist_matrix)
            if cost < best_cost:
                best_cost = cost
                best_tour = candidate_tour

        return best_tour, round(best_cost, 3)

    @classmethod
    def build_delivery_route(
        cls,
        depot: str,
        destinations: List[str],
        dist_matrix: Dict[str, Dict[str, float]],
        path_matrix: Dict[str, Dict[str, List[str]]],
        apply_2opt: bool = True,
        avg_speed_kmh: float = 30.0,
        use_exact_if_small: bool = False
    ) -> DeliveryRoute:
        """
        Orchestrates route creation using Nearest-Neighbor + 2-Opt (or Exact TSP for small V).
        Expands the high-level tour into detailed physical road legs.
        """
        t0 = time.perf_counter()

        if not destinations:
            return DeliveryRoute(
                depot_node=depot,
                stop_sequence=[depot, depot],
                total_distance_km=0.0,
                estimated_time_mins=0.0,
                leg_details=[],
                execution_time_ms=0.0
            )

        unique_stops = [d for d in set(destinations) if d != depot]

        # Step 1: Initial Nearest Neighbor tour (or Exact Brute-Force if requested and feasible)
        if use_exact_if_small and len(unique_stops) <= 8:
            final_tour, final_dist = cls.solve_exact_brute_force(depot, destinations, dist_matrix)
            algo_name = "Exact Brute-Force TSP (Global Optimum)"
        else:
            nn_tour = cls.solve_nearest_neighbor(depot, destinations, dist_matrix)
            nn_dist = cls.calculate_tour_length(nn_tour, dist_matrix)

            final_tour = nn_tour
            final_dist = nn_dist
            algo_name = "Nearest-Neighbor"

            # Step 2: 2-Opt local search refinement
            if apply_2opt and len(final_tour) > 3:
                opt_tour, opt_dist, iters = cls.two_opt_optimize(final_tour, dist_matrix)
                final_tour = opt_tour
                final_dist = opt_dist
                algo_name = f"Nearest-Neighbor + 2-Opt ({iters} passes)"

        # Step 3: Expand physical turn-by-turn road paths
        speed = max(5.0, float(avg_speed_kmh))
        leg_details = []
        total_time_mins = 0.0
        for i in range(len(final_tour) - 1):
            from_node = final_tour[i]
            to_node = final_tour[i + 1]
            leg_dist = dist_matrix.get(from_node, {}).get(to_node, 0.0)
            road_path = path_matrix.get(from_node, {}).get(to_node, [from_node, to_node])
            # Estimate speed + 5 min delivery drop-off handling per customer stop
            handling_time = 5.0 if to_node != depot else 0.0
            if leg_dist == float('inf'):
                leg_time = 0.0
            else:
                leg_time = round((leg_dist / speed) * 60.0 + handling_time, 1)
                total_time_mins += leg_time

            leg_details.append({
                "leg_index": i + 1,
                "from_node": from_node,
                "to_node": to_node,
                "distance_km": leg_dist,
                "travel_and_drop_mins": leg_time,
                "physical_road_path": road_path
            })

        elapsed_ms = (time.perf_counter() - t0) * 1000

        return DeliveryRoute(
            depot_node=depot,
            stop_sequence=final_tour,
            total_distance_km=round(final_dist, 3) if final_dist != float('inf') else float('inf'),
            estimated_time_mins=round(total_time_mins, 1),
            leg_details=leg_details,
            algorithm_used=algo_name,
            execution_time_ms=round(elapsed_ms, 4)
        )

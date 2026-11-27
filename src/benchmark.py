"""
benchmark.py - Automated Performance Testing, Empirical Profiling & Chart Generation
Tests the Mini-Courier Planner across small, medium, and large datasets,
recording execution latencies and generating publication-grade visualization plots.
"""

import os
import random
import time
from typing import List, Dict, Any, Tuple
import matplotlib
matplotlib.use('Agg') # Headless rendering for server/CLI
import matplotlib.pyplot as plt
import numpy as np

from src.models import Parcel, DeliveryPoint, Vehicle
from src.sorting import ParcelSorter
from src.knapsack import KnapsackOptimizer
from src.graph import DeliveryNetwork
from src.tsp_solver import TSPSolver
from src.planner import MiniCourierPlanner


class BenchmarkSuite:
    """
    Automated benchmark suite evaluating algorithmic components across varying problem sizes.
    """

    CHARTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports", "charts")

    @classmethod
    def ensure_output_dir(cls):
        os.makedirs(cls.CHARTS_DIR, exist_ok=True)

    @classmethod
    def generate_synthetic_network(
        cls,
        num_nodes: int = 15,
        grid_size: float = 30.0,
        depot_id: str = "DEPOT"
    ) -> DeliveryNetwork:
        """
        Generates a connected planar road network with realistic coordinates and road weights.
        """
        random.seed(42) # Deterministic for reproducible benchmark
        net = DeliveryNetwork()

        # Add depot at center
        net.add_node(DeliveryPoint(
            node_id=depot_id,
            name="Central Depot",
            coordinates=(grid_size / 2.0, grid_size / 2.0),
            address="Central Logistics Hub"
        ))

        # Add peripheral delivery points
        for i in range(1, num_nodes):
            nid = f"LOC_{i:02d}"
            gx = round(random.uniform(2.0, grid_size - 2.0), 2)
            gy = round(random.uniform(2.0, grid_size - 2.0), 2)
            net.add_node(DeliveryPoint(
                node_id=nid,
                name=f"Hub Sector {i}",
                coordinates=(gx, gy),
                address=f"Street {i*3}, Sector {i}"
            ))

        nodes = net.get_nodes()
        # Connect nodes using Delaunay / nearest neighbor style edges to form realistic road mesh
        for i in range(len(nodes)):
            u = nodes[i]
            ux, uy = net.nodes[u].coordinates
            # Sort other nodes by Euclidean distance
            neighbors = sorted(
                [v for v in nodes if v != u],
                key=lambda v: np.hypot(ux - net.nodes[v].coordinates[0], uy - net.nodes[v].coordinates[1])
            )
            # Connect to 2 to 4 nearest neighbors
            k_connect = min(len(neighbors), random.randint(2, 4))
            for v in neighbors[:k_connect]:
                vx, vy = net.nodes[v].coordinates
                dist_km = round(np.hypot(ux - vx, uy - vy) * 1.3, 2) # 1.3 road curvature factor
                net.add_edge(u, v, dist_km, bidirectional=True)

        return net

    @classmethod
    def generate_synthetic_parcels(
        cls,
        count: int,
        network_nodes: List[str],
        depot_id: str = "DEPOT"
    ) -> List[Parcel]:
        """
        Generates synthetic parcels with realistic weights, values, deadlines, and destinations.
        """
        random.seed(101)
        valid_destinations = [n for n in network_nodes if n != depot_id]
        if not valid_destinations:
            valid_destinations = [f"LOC_{i:02d}" for i in range(1, 10)]

        parcels = []
        tiers = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        weights_pool = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15]

        for i in range(1, count + 1):
            tier = random.choices(tiers, weights=[0.1, 0.25, 0.45, 0.2])[0]
            deadline = round(random.choice([1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0]), 1)
            p = Parcel(
                parcel_id=f"PKG-{i:04d}",
                customer_name=f"Customer_{i}",
                destination=random.choice(valid_destinations),
                weight=random.choice(weights_pool),
                volume=random.randint(1, 5),
                priority_level=tier,
                deadline_hours=deadline,
                item_value=random.randint(50, 1500)
            )
            parcels.append(p)
        return parcels

    # --------------------------------------------------------------------------
    # Benchmark 1: Sorting Algorithms
    # --------------------------------------------------------------------------
    @classmethod
    def run_sorting_benchmark(
        cls,
        sizes: List[int] = [10, 50, 100, 200, 500, 1000, 2000]
    ) -> Dict[str, List[float]]:
        """Benchmarks MergeSort, QuickSort, HeapSort, and Builtin TimSort across N."""
        results = {"MergeSort": [], "QuickSort": [], "HeapSort": [], "TimSort": []}

        for n in sizes:
            parcels = cls.generate_synthetic_parcels(n, ["LOC_A", "LOC_B", "LOC_C"])

            # MergeSort
            t0 = time.perf_counter()
            ParcelSorter.merge_sort(parcels)
            results["MergeSort"].append((time.perf_counter() - t0) * 1000)

            # QuickSort
            t0 = time.perf_counter()
            ParcelSorter.quick_sort(parcels)
            results["QuickSort"].append((time.perf_counter() - t0) * 1000)

            # HeapSort
            t0 = time.perf_counter()
            ParcelSorter.heap_sort(parcels)
            results["HeapSort"].append((time.perf_counter() - t0) * 1000)

            # TimSort
            t0 = time.perf_counter()
            sorted(parcels, key=ParcelSorter.default_deadline_key)
            results["TimSort"].append((time.perf_counter() - t0) * 1000)

        cls.plot_sorting_chart(sizes, results)
        return results

    @classmethod
    def plot_sorting_chart(cls, sizes: List[int], data: Dict[str, List[float]]):
        cls.ensure_output_dir()
        plt.figure(figsize=(9, 5.5), dpi=300)
        plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

        markers = {'MergeSort': 'o', 'QuickSort': 's', 'HeapSort': '^', 'TimSort': 'd'}
        colors = {'MergeSort': '#1f77b4', 'QuickSort': '#ff7f0e', 'HeapSort': '#2ca02c', 'TimSort': '#9467bd'}

        for algo, times in data.items():
            plt.plot(sizes, times, marker=markers.get(algo, 'o'), color=colors.get(algo, '#333333'),
                     linewidth=2, label=algo)

        plt.title("Phase 2: Parcel Prioritization Sorting Runtime vs Dataset Size N", fontsize=13, fontweight='bold', pad=12)
        plt.xlabel("Number of Parcels (N)", fontsize=11)
        plt.ylabel("Execution Time (milliseconds)", fontsize=11)
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.legend(fontsize=10, loc='upper left')
        plt.tight_layout()

        out_path = os.path.join(cls.CHARTS_DIR, "sorting_comparison.png")
        plt.savefig(out_path)
        plt.close()
        print(f"[Chart Generated] {out_path}")

    # --------------------------------------------------------------------------
    # Benchmark 2: Knapsack DP Scaling
    # --------------------------------------------------------------------------
    @classmethod
    def run_knapsack_benchmark(
        cls,
        sizes: List[int] = [10, 25, 50, 100, 200, 400],
        capacities: List[int] = [50, 100, 200]
    ) -> Dict[str, Any]:
        """Benchmarks 2D DP Table vs 1D Space-Optimized DP vs Fractional across (N, W)."""
        res_2d = {W: [] for W in capacities}
        res_1d = {W: [] for W in capacities}

        for W in capacities:
            for n in sizes:
                parcels = cls.generate_synthetic_parcels(n, ["LOC_A", "LOC_B"])
                # 2D DP
                plan = KnapsackOptimizer.solve_01_knapsack(parcels, W)
                res_2d[W].append(plan.execution_time_ms)

                # 1D DP
                _, t1d = KnapsackOptimizer.solve_01_knapsack_space_optimized(parcels, W)
                res_1d[W].append(t1d)

        cls.plot_knapsack_chart(sizes, res_2d, capacities)
        return {"2D_DP": res_2d, "1D_DP": res_1d}

    @classmethod
    def plot_knapsack_chart(cls, sizes: List[int], data_2d: Dict[int, List[float]], capacities: List[int]):
        cls.ensure_output_dir()
        plt.figure(figsize=(9, 5.5), dpi=300)

        colors = ['#2b5c8f', '#e26d5c', '#38b000']
        for idx, W in enumerate(capacities):
            plt.plot(sizes, data_2d[W], marker='o', linewidth=2, color=colors[idx % len(colors)],
                     label=f"0/1 DP (Payload W={W}kg)")

        plt.title("Phase 2: Knapsack DP Runtime Scaling O(N * W)", fontsize=13, fontweight='bold', pad=12)
        plt.xlabel("Number of Parcels (N)", fontsize=11)
        plt.ylabel("Execution Time (milliseconds)", fontsize=11)
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.legend(fontsize=10)
        plt.tight_layout()

        out_path = os.path.join(cls.CHARTS_DIR, "knapsack_scaling.png")
        plt.savefig(out_path)
        plt.close()
        print(f"[Chart Generated] {out_path}")

    # --------------------------------------------------------------------------
    # Benchmark 3: Dijkstra vs TSP Route Optimization
    # --------------------------------------------------------------------------
    @classmethod
    def run_routing_benchmark(
        cls,
        stop_counts: List[int] = [4, 6, 8, 10, 15, 20, 25]
    ) -> Dict[str, List[float]]:
        """Compares Dijkstra APSP, Nearest Neighbor, 2-Opt, and Exact Brute Force."""
        net = cls.generate_synthetic_network(num_nodes=30)
        results = {
            "Dijkstra_APSP": [],
            "TSP_NearestNeighbor": [],
            "TSP_2Opt": [],
            "TSP_ExactBruteForce": []
        }

        all_nodes = [n for n in net.get_nodes() if n != "DEPOT"]

        for k in stop_counts:
            chosen = all_nodes[:k]
            stops = ["DEPOT"] + chosen

            # Dijkstra APSP
            t0 = time.perf_counter()
            d_mat, p_mat = net.compute_distance_matrix(stops)
            t_dijk = (time.perf_counter() - t0) * 1000
            results["Dijkstra_APSP"].append(t_dijk)

            # TSP Nearest Neighbor
            t0 = time.perf_counter()
            nn_tour = TSPSolver.solve_nearest_neighbor("DEPOT", chosen, d_mat)
            t_nn = (time.perf_counter() - t0) * 1000
            results["TSP_NearestNeighbor"].append(t_nn)

            # TSP 2-Opt
            t0 = time.perf_counter()
            TSPSolver.two_opt_optimize(nn_tour, d_mat)
            t_2opt = (time.perf_counter() - t0) * 1000
            results["TSP_2Opt"].append(t_2opt)

            # TSP Brute Force (only for k <= 9 to prevent combinatorial explosion)
            if k <= 9:
                t0 = time.perf_counter()
                TSPSolver.solve_exact_brute_force("DEPOT", chosen, d_mat)
                t_bf = (time.perf_counter() - t0) * 1000
                results["TSP_ExactBruteForce"].append(t_bf)
            else:
                results["TSP_ExactBruteForce"].append(None)

        cls.plot_routing_chart(stop_counts, results)
        return results

    @classmethod
    def plot_routing_chart(cls, stops: List[int], results: Dict[str, List[float]]):
        cls.ensure_output_dir()
        plt.figure(figsize=(9.5, 5.5), dpi=300)

        plt.plot(stops, results["Dijkstra_APSP"], marker='s', color='#17becf', linewidth=2, label="Dijkstra APSP O(k*(V+E)logV)")
        plt.plot(stops, results["TSP_NearestNeighbor"], marker='o', color='#ff7f0e', linewidth=2, label="TSP Nearest Neighbor O(k^2)")
        plt.plot(stops, results["TSP_2Opt"], marker='^', color='#2ca02c', linewidth=2, label="TSP 2-Opt Refinement O(k^2)")

        # Filter valid brute force points
        bf_stops = [s for s, t in zip(stops, results["TSP_ExactBruteForce"]) if t is not None]
        bf_times = [t for t in results["TSP_ExactBruteForce"] if t is not None]
        if bf_stops:
            plt.plot(bf_stops, bf_times, marker='x', color='#d62728', linewidth=2, linestyle='--',
                     label="Exact Brute-Force O(k!) [Exponential]")

        plt.title("Phase 3: Route Optimization & Shortest Path Runtimes vs Delivery Stops", fontsize=13, fontweight='bold', pad=12)
        plt.xlabel("Number of Delivery Stops (k)", fontsize=11)
        plt.ylabel("Execution Time (milliseconds)", fontsize=11)
        plt.yscale('log')
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.legend(fontsize=9.5, loc='upper left')
        plt.tight_layout()

        out_path = os.path.join(cls.CHARTS_DIR, "routing_performance.png")
        plt.savefig(out_path)
        plt.close()
        print(f"[Chart Generated] {out_path}")

    # --------------------------------------------------------------------------
    # Benchmark 4: Pipeline Breakdown & Map Plot
    # --------------------------------------------------------------------------
    @classmethod
    def plot_pipeline_pie(cls, report: Any):
        cls.ensure_output_dir()
        plt.figure(figsize=(7, 6), dpi=300)
        labels = list(report.phase_breakdown_percentages.keys())
        sizes = list(report.phase_breakdown_percentages.values())
        colors = ['#4e79a7', '#f28e2b', '#59a14f', '#edc948']
        explode = (0.05, 0.05, 0.05, 0.05)

        plt.pie(sizes, explode=explode, labels=labels, autopct='%1.1f%%',
                shadow=True, startangle=140, colors=colors, textprops={'fontsize': 11})
        plt.title("Phase 4: Courier Planner Latency Breakdown Across Components", fontsize=12, fontweight='bold', pad=12)
        plt.tight_layout()

        out_path = os.path.join(cls.CHARTS_DIR, "pipeline_breakdown.png")
        plt.savefig(out_path)
        plt.close()
        print(f"[Chart Generated] {out_path}")

    @classmethod
    def plot_route_map(cls, net: DeliveryNetwork, route: Any, depot_id: str = "DEPOT"):
        cls.ensure_output_dir()
        plt.figure(figsize=(10, 8), dpi=300)

        # Plot all background road network edges
        visited_edges = set()
        for u in net.adj:
            ux, uy = net.nodes[u].coordinates
            for v, _, _ in net.adj[u]:
                edge_id = tuple(sorted([u, v]))
                if edge_id not in visited_edges:
                    visited_edges.add(edge_id)
                    vx, vy = net.nodes[v].coordinates
                    plt.plot([ux, vx], [uy, vy], color='#d3d3d3', linestyle=':', linewidth=1.2, zorder=1)

        # Plot all network nodes
        for nid, point in net.nodes.items():
            x, y = point.coordinates
            if nid == depot_id:
                plt.scatter(x, y, color='#d62728', s=160, zorder=5, marker='s', label="Central Depot")
                plt.text(x, y + 0.7, f" {nid}", fontsize=10, fontweight='bold', color='#d62728')
            elif nid in route.stop_sequence:
                plt.scatter(x, y, color='#1f77b4', s=120, zorder=4, marker='o')
                plt.text(x, y + 0.6, f" {nid}", fontsize=9, fontweight='bold', color='#1f77b4')
            else:
                plt.scatter(x, y, color='#a0a0a0', s=40, zorder=2, marker='.')

        # Plot optimized delivery tour with arrows
        tour = route.stop_sequence
        for i in range(len(tour) - 1):
            u = tour[i]
            v = tour[i + 1]
            ux, uy = net.nodes[u].coordinates
            vx, vy = net.nodes[v].coordinates
            plt.annotate(
                '', xy=(vx, vy), xytext=(ux, uy),
                arrowprops=dict(arrowstyle="->", color='#e63946', lw=2.2, mutation_scale=15),
                zorder=3
            )
            # Add stop order number badge
            if i > 0 and u != depot_id:
                plt.text(ux, uy - 0.9, f"Stop #{i}", fontsize=8, color='#023047', fontweight='bold',
                         bbox=dict(boxstyle="round,pad=0.2", facecolor="#ffb703", alpha=0.8))

        plt.title(f"Optimized Courier Tour: {route.total_distance_km:.2f} km ({route.algorithm_used})",
                  fontsize=13, fontweight='bold', pad=14)
        plt.xlabel("X Coordinate (km)", fontsize=11)
        plt.ylabel("Y Coordinate (km)", fontsize=11)
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.legend(loc='upper right', fontsize=10)
        plt.tight_layout()

        out_path = os.path.join(cls.CHARTS_DIR, "route_map_visualization.png")
        plt.savefig(out_path)
        plt.close()
        print(f"[Chart Generated] {out_path}")

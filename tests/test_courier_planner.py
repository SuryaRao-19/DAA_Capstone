"""
test_courier_planner.py - Unit and Integration Test Suite
Validates correctness of Sorting, Knapsack DP, Dijkstra, and TSP algorithms.
"""

import unittest
from src.models import Parcel, DeliveryPoint, Vehicle
from src.sorting import ParcelSorter
from src.knapsack import KnapsackOptimizer
from src.graph import DeliveryNetwork
from src.tsp_solver import TSPSolver
from src.planner import MiniCourierPlanner


class TestCourierPlanner(unittest.TestCase):

    def setUp(self):
        # Sample test parcels
        self.p1 = Parcel("P1", "Alice", "LocA", weight=10, priority_level="CRITICAL", deadline_hours=1.0, item_value=100)
        self.p2 = Parcel("P2", "Bob", "LocB", weight=20, priority_level="HIGH", deadline_hours=2.0, item_value=200)
        self.p3 = Parcel("P3", "Charlie", "LocC", weight=30, priority_level="MEDIUM", deadline_hours=3.0, item_value=150)
        self.parcels = [self.p3, self.p1, self.p2]

        # Simple test network
        # DEPOT --(10)--> LocA --(15)--> LocB
        #   |               |              |
        #  (25)            (5)            (10)
        #   v               v              v
        # LocC <-----------+-------------+
        self.net = DeliveryNetwork()
        self.net.add_node(DeliveryPoint("DEPOT", "Central Depot", coordinates=(0, 0)))
        self.net.add_node(DeliveryPoint("LocA", "Location A", coordinates=(10, 0)))
        self.net.add_node(DeliveryPoint("LocB", "Location B", coordinates=(25, 0)))
        self.net.add_node(DeliveryPoint("LocC", "Location C", coordinates=(10, 10)))

        self.net.add_edge("DEPOT", "LocA", distance_km=10.0)
        self.net.add_edge("LocA", "LocB", distance_km=15.0)
        self.net.add_edge("LocA", "LocC", distance_km=5.0)
        self.net.add_edge("DEPOT", "LocC", distance_km=25.0)
        self.net.add_edge("LocB", "LocC", distance_km=10.0)

    # --------------------------------------------------------------------------
    # 1. Sorting Tests
    # --------------------------------------------------------------------------
    def test_mergesort_deadline_order(self):
        sorted_p, cmp_count = ParcelSorter.merge_sort(self.parcels)
        self.assertEqual([p.parcel_id for p in sorted_p], ["P1", "P2", "P3"])
        self.assertGreater(cmp_count, 0)

    def test_quicksort_deadline_order(self):
        sorted_p, cmp_count = ParcelSorter.quick_sort(self.parcels)
        self.assertEqual([p.parcel_id for p in sorted_p], ["P1", "P2", "P3"])
        self.assertGreater(cmp_count, 0)

    def test_heapsort_deadline_order(self):
        sorted_p, cmp_count = ParcelSorter.heap_sort(self.parcels)
        self.assertEqual([p.parcel_id for p in sorted_p], ["P1", "P2", "P3"])

    # --------------------------------------------------------------------------
    # 2. Knapsack DP Tests
    # --------------------------------------------------------------------------
    def test_knapsack_within_capacity(self):
        capacity = 30
        plan = KnapsackOptimizer.solve_01_knapsack(self.parcels, capacity=capacity)
        self.assertLessEqual(plan.total_weight, capacity)
        self.assertGreater(len(plan.selected_parcels), 0)
        # P1 (10kg) and P2 (20kg) = 30kg, which has much higher combined score than P3 (30kg) alone
        selected_ids = {p.parcel_id for p in plan.selected_parcels}
        self.assertIn("P1", selected_ids)
        self.assertIn("P2", selected_ids)
        self.assertNotIn("P3", selected_ids)

    def test_knapsack_space_optimized_equivalence(self):
        capacity = 35
        plan_2d = KnapsackOptimizer.solve_01_knapsack(self.parcels, capacity)
        val_1d, _ = KnapsackOptimizer.solve_01_knapsack_space_optimized(self.parcels, capacity)
        # Total composite scores in 2D vs 1D should match rounded values
        self.assertEqual(int(round(plan_2d.total_value_score)), val_1d)

    def test_knapsack_zero_capacity(self):
        plan = KnapsackOptimizer.solve_01_knapsack(self.parcels, capacity=0)
        self.assertEqual(plan.total_weight, 0)
        self.assertEqual(len(plan.selected_parcels), 0)

    # --------------------------------------------------------------------------
    # 3. Graph and Dijkstra Tests
    # --------------------------------------------------------------------------
    def test_dijkstra_shortest_paths(self):
        # Shortest path from DEPOT to LocC:
        # Direct DEPOT -> LocC = 25
        # Via LocA: DEPOT -> LocA (10) + LocA -> LocC (5) = 15!
        dist, _, path = self.net.get_shortest_path_between("DEPOT", "LocC")
        self.assertEqual(dist, 15.0)
        self.assertEqual(path, ["DEPOT", "LocA", "LocC"])

    def test_distance_matrix_symmetry(self):
        matrix, _ = self.net.compute_distance_matrix(["DEPOT", "LocA", "LocB", "LocC"])
        for u in matrix:
            for v in matrix:
                self.assertAlmostEqual(matrix[u][v], matrix[v][u], places=2)

    # --------------------------------------------------------------------------
    # 4. TSP Optimization Tests
    # --------------------------------------------------------------------------
    def test_nearest_neighbor_tour_validity(self):
        destinations = ["LocA", "LocB", "LocC"]
        d_mat, _ = self.net.compute_distance_matrix(["DEPOT"] + destinations)
        tour = TSPSolver.solve_nearest_neighbor("DEPOT", destinations, d_mat)
        
        self.assertEqual(tour[0], "DEPOT")
        self.assertEqual(tour[-1], "DEPOT")
        self.assertEqual(set(tour), {"DEPOT", "LocA", "LocB", "LocC"})
        self.assertEqual(len(tour), 5) # DEPOT -> d1 -> d2 -> d3 -> DEPOT

    def test_2opt_non_increasing_cost(self):
        destinations = ["LocA", "LocB", "LocC"]
        d_mat, _ = self.net.compute_distance_matrix(["DEPOT"] + destinations)
        initial_tour = TSPSolver.solve_nearest_neighbor("DEPOT", destinations, d_mat)
        initial_cost = TSPSolver.calculate_tour_length(initial_tour, d_mat)
        
        opt_tour, opt_cost, iters = TSPSolver.two_opt_optimize(initial_tour, d_mat)
        self.assertLessEqual(opt_cost, initial_cost)

    def test_brute_force_exact_tsp_comparison(self):
        destinations = ["LocA", "LocB", "LocC"]
        d_mat, _ = self.net.compute_distance_matrix(["DEPOT"] + destinations)
        exact_tour, exact_cost = TSPSolver.solve_exact_brute_force("DEPOT", destinations, d_mat)
        
        nn_tour = TSPSolver.solve_nearest_neighbor("DEPOT", destinations, d_mat)
        opt_tour, opt_cost, _ = TSPSolver.two_opt_optimize(nn_tour, d_mat)
        
        # 2-Opt on this small graph should achieve exact optimum or be within 10%
        self.assertLessEqual(opt_cost, exact_cost * 1.10)

    # --------------------------------------------------------------------------
    # 5. Integrated Planner End-to-End Test
    # --------------------------------------------------------------------------
    def test_integrated_courier_planner(self):
        vehicle = Vehicle(max_weight_capacity=30)
        planner = MiniCourierPlanner(self.net, depot_node="DEPOT", vehicle=vehicle)
        report = planner.plan_delivery_trip(self.parcels, sorting_algorithm="MergeSort")

        self.assertEqual(report.total_parcels_received, 3)
        self.assertLessEqual(report.packing_plan.total_weight, 30)
        self.assertGreater(report.route_details.total_distance_km, 0.0)
        self.assertEqual(report.route_details.stop_sequence[0], "DEPOT")
        self.assertEqual(report.route_details.stop_sequence[-1], "DEPOT")
        self.assertIn("Sorting", report.phase_breakdown_percentages)

    # --------------------------------------------------------------------------
    # 6. Dynamic Traffic, Multi-Trip, Generator & Web Dashboard API Tests
    # --------------------------------------------------------------------------
    def test_dynamic_traffic_rerouting_and_blockage(self):
        # Baseline shortest DEPOT -> LocC is DEPOT -> LocA -> LocC (15 km)
        # Block LocA <-> LocC so Dijkstra dynamically reroutes via DEPOT -> LocC (25 km)
        net = self.net.clone()
        net.set_edge_traffic("LocA", "LocC", blocked=True)
        dist, _, path = net.get_shortest_path_between("DEPOT", "LocC")
        self.assertEqual(dist, 25.0)
        self.assertEqual(path, ["DEPOT", "LocC"])

        # Heavy traffic on DEPOT <-> LocA (3.0x -> effective 30km) also reroutes to direct edge (25km)
        net.reset_traffic()
        net.set_edge_traffic("DEPOT", "LocA", multiplier=3.0)
        dist2, _, path2 = net.get_shortest_path_between("DEPOT", "LocC")
        self.assertEqual(dist2, 25.0)
        self.assertEqual(path2, ["DEPOT", "LocC"])

    def test_multi_trip_wave_dispatch(self):
        vehicle = Vehicle(max_weight_capacity=30, avg_speed_kmh=40.0)
        planner = MiniCourierPlanner(self.net, depot_node="DEPOT", vehicle=vehicle)
        reports = planner.plan_multi_trip_dispatch(self.parcels, sorting_algorithm="QuickSort")
        self.assertEqual(len(reports), 2)
        dispatched_ids = {
            p.parcel_id
            for rep in reports
            for p in rep.packing_plan.selected_parcels
        }
        self.assertEqual(dispatched_ids, {"P1", "P2", "P3"})

    def test_dynamic_parcel_generator(self):
        from src.data_generator import generate_parcel_objects
        batch_a = generate_parcel_objects(10, prefix="DYN", seed=123)
        batch_b = generate_parcel_objects(10, prefix="DYN", seed=456)
        self.assertEqual(len(batch_a), 10)
        self.assertNotEqual([p.to_dict() for p in batch_a], [p.to_dict() for p in batch_b])

    def test_web_dashboard_http_api(self):
        import json
        import threading
        import urllib.request
        from src.web_dashboard import create_server

        server = create_server(host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                overview_html = resp.read().decode("utf-8")
                self.assertIn("Capstone Report", overview_html)
                self.assertIn("/dashboard", overview_html)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/dashboard", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                dash_html = resp.read().decode("utf-8")
                self.assertIn("Delivery Route Map", dash_html)
                self.assertIn("Overview Report", dash_html)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=5) as resp:
                state_data = json.loads(resp.read().decode("utf-8"))
                self.assertIn("network", state_data)
                self.assertGreater(len(state_data["network"]["nodes"]), 0)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/plan",
                data=json.dumps({
                    "dataset": "random",
                    "random_count": 14,
                    "random_seed": 77,
                    "capacity": 40,
                    "speed_kmh": 35,
                    "sorting_algorithm": "HeapSort",
                    "apply_2opt": True,
                    "multi_trip": True,
                    "traffic": {"mode": "random", "seed": 99},
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                plan_data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(plan_data["parcels_input"]), 14)
                self.assertGreaterEqual(len(plan_data["trips"]), 1)
                self.assertIn("dp_visualization", plan_data["trips"][0])
                self.assertIn("knapsack_1d", plan_data["trips"][0])
                self.assertIn("tsp_comparison", plan_data["trips"][0])
                self.assertIn("apsp", plan_data["trips"][0])
                self.assertIn("full_apsp", plan_data)
                self.assertIn("sorting_benchmark", plan_data)

            bm_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/benchmark",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(bm_req, timeout=15) as resp:
                bm_data = json.loads(resp.read().decode("utf-8"))
                self.assertIn("sorting", bm_data)
                self.assertIn("knapsack", bm_data)
                self.assertIn("routing", bm_data)
        finally:
            server.shutdown()
            server.server_close()

    def test_vercel_entrypoint_path_resolution(self):
        import json
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer
        from api.index import handler, resolve_vercel_path

        self.assertEqual(resolve_vercel_path("/api/index?__route=/"), "/")
        self.assertEqual(resolve_vercel_path("/api/index?__route=/dashboard&dataset=random"), "/dashboard?dataset=random")
        self.assertEqual(resolve_vercel_path("/api/index?__route=/api/plan"), "/api/plan")

        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/index?__route=/dashboard", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("Delivery Route Map", resp.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()

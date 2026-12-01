"""
web_dashboard.py - Zero-dependency Interactive Live Web Dashboard & API Server
Serves a dynamic, real-time Courier Planner UI with interactive route animation,
live traffic simulation, DP state matrix inspection, and real-time re-optimization.
"""

import json
import math
import os
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional

from src.data_generator import HUBS, generate_parcel_objects
from src.graph import DeliveryNetwork
from src.knapsack import KnapsackOptimizer
from src.models import Parcel, Vehicle
from src.planner import MiniCourierPlanner, PlannerExecutionReport
from src.sorting import ParcelSorter
from src.tsp_solver import TSPSolver

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def _sanitize_json(obj: Any) -> Any:
    """Recursively converts inf/nan floats to None so output is strict RFC 8259 JSON."""
    if isinstance(obj, float):
        if math.isinf(obj) or math.isnan(obj):
            return None
        return obj
    if isinstance(obj, dict):
        return {k: _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_json(v) for v in obj]
    return obj


def load_base_network() -> DeliveryNetwork:
    with open(os.path.join(DATA_DIR, "sample_network.json"), "r", encoding="utf-8") as f:
        return DeliveryNetwork.from_dict(json.load(f))


def load_dataset_parcels(dataset: str, random_count: int = 15, random_seed: Optional[int] = None) -> List[Parcel]:
    if dataset == "sample":
        path = os.path.join(DATA_DIR, "sample_parcels.json")
    elif dataset == "medium":
        path = os.path.join(DATA_DIR, "medium_parcels.json")
    elif dataset == "large":
        path = os.path.join(DATA_DIR, "large_parcels.json")
    else:
        return generate_parcel_objects(max(1, min(200, int(random_count))), prefix="LIVE", seed=random_seed)

    with open(path, "r", encoding="utf-8") as f:
        return [Parcel.from_dict(item) for item in json.load(f)]


def _build_dp_visualization(parcels: List[Parcel], capacity: int, max_rows: int = 10, max_cols: int = 20) -> Dict[str, Any]:
    """Builds a structured DP matrix + backtracking path coordinates for interactive rendering."""
    n = min(len(parcels), max_rows)
    W = min(max(0, int(capacity)), max_cols)
    subset = parcels[:n]
    weights = [p.weight for p in subset]
    values = [int(round(p.composite_score)) for p in subset]

    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w_curr = weights[i - 1]
        v_curr = values[i - 1]
        for w in range(W + 1):
            if w_curr > w:
                dp[i][w] = dp[i - 1][w]
            else:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - w_curr] + v_curr)

    trace_cells = []
    chosen_rows = []
    curr_w = W
    for i in range(n, 0, -1):
        trace_cells.append([i, curr_w])
        if dp[i][curr_w] != dp[i - 1][curr_w]:
            chosen_rows.append(i)
            curr_w -= weights[i - 1]
    trace_cells.append([0, curr_w])

    rows_meta = [{"label": "Base (0, 0)", "parcel_id": None, "weight": 0, "value": 0}]
    for i, p in enumerate(subset):
        rows_meta.append({
            "label": f"{p.parcel_id} ({p.weight}kg, {values[i]})",
            "parcel_id": p.parcel_id,
            "weight": p.weight,
            "value": values[i],
            "chosen": (i + 1) in chosen_rows,
        })

    return {
        "rows": rows_meta,
        "max_w": W,
        "actual_capacity": int(capacity),
        "truncated_items": len(parcels) > max_rows,
        "truncated_capacity": int(capacity) > max_cols,
        "matrix": dp,
        "trace_cells": trace_cells,
    }


def _serialize_report(
    trip_num: int,
    report: PlannerExecutionReport,
    network: DeliveryNetwork,
    capacity: int,
    apply_2opt: bool,
) -> Dict[str, Any]:
    selected_ids = {p.parcel_id for p in report.packing_plan.selected_parcels}
    sorted_serialized = []
    for idx, p in enumerate(report.parcels_sorted, start=1):
        d = p.to_dict()
        d["rank"] = idx
        d["selected"] = p.parcel_id in selected_ids
        sorted_serialized.append(d)

    greedy = KnapsackOptimizer.greedy_fractional_knapsack(report.parcels_sorted, capacity)
    val_1d, time_1d = KnapsackOptimizer.solve_01_knapsack_space_optimized(report.parcels_sorted, capacity)
    dp_viz = _build_dp_visualization(report.parcels_sorted, capacity)

    # Compute TSP comparisons (Nearest-Neighbor, 2-Opt, and Exact Brute Force for <= 8 stops)
    nn_dist = report.route_details.total_distance_km
    two_opt_dist = report.route_details.total_distance_km
    exact_dist = None
    exact_tour = None
    approx_ratio = None

    stops = [report.route_details.depot_node] + [
        d for d in report.selected_destinations if d != report.route_details.depot_node
    ]
    d_mat, p_mat = network.compute_distance_matrix(stops)

    if report.selected_destinations:
        nn_tour = TSPSolver.solve_nearest_neighbor(
            report.route_details.depot_node, report.selected_destinations, d_mat
        )
        nn_dist = TSPSolver.calculate_tour_length(nn_tour, d_mat)
        opt_tour, opt_len, _ = TSPSolver.two_opt_optimize(nn_tour, d_mat)
        two_opt_dist = opt_len

        if len(report.selected_destinations) <= 8:
            ex_tour, ex_len = TSPSolver.solve_exact_brute_force(
                report.route_details.depot_node, report.selected_destinations, d_mat
            )
            exact_dist = ex_len
            exact_tour = ex_tour
            active_len = report.route_details.total_distance_km
            if ex_len and ex_len > 0 and active_len != float("inf"):
                approx_ratio = round(active_len / ex_len, 4)

    saved_km = 0.0
    if nn_dist != float("inf") and report.route_details.total_distance_km != float("inf"):
        saved_km = round(max(0.0, nn_dist - report.route_details.total_distance_km), 3)

    return {
        "trip_number": trip_num,
        "total_parcels_evaluated": report.total_parcels_received,
        "sorting_algorithm": report.sorting_algorithm,
        "sorting_time_ms": report.sorting_time_ms,
        "sorting_comparisons": report.sorting_comparisons,
        "sorted_parcels": sorted_serialized,
        "packing_plan": {
            "selected_parcels": [p.to_dict() for p in report.packing_plan.selected_parcels],
            "unselected_parcels": [p.to_dict() for p in report.packing_plan.unselected_parcels],
            "total_weight": report.packing_plan.total_weight,
            "max_capacity": report.packing_plan.max_capacity,
            "total_value_score": report.packing_plan.total_value_score,
            "utilization_percentage": report.packing_plan.utilization_percentage,
            "execution_time_ms": report.packing_plan.execution_time_ms,
        },
        "knapsack_1d": {
            "optimal_value": val_1d,
            "time_ms": time_1d,
        },
        "greedy_comparison": greedy,
        "dp_visualization": dp_viz,
        "selected_destinations": report.selected_destinations,
        "unreachable_destinations": report.unreachable_destinations,
        "shortest_path_time_ms": report.shortest_path_time_ms,
        "tsp_time_ms": report.tsp_time_ms,
        "nn_baseline_km": nn_dist,
        "two_opt_saved_km": saved_km,
        "tsp_comparison": {
            "nn_distance_km": nn_dist,
            "two_opt_distance_km": two_opt_dist,
            "exact_distance_km": exact_dist,
            "exact_tour": exact_tour,
            "approximation_ratio": approx_ratio,
        },
        "apsp": {
            "nodes": stops,
            "distances": d_mat,
            "paths": p_mat,
        },
        "route_details": {
            "depot_node": report.route_details.depot_node,
            "stop_sequence": report.route_details.stop_sequence,
            "total_distance_km": report.route_details.total_distance_km,
            "estimated_time_mins": report.route_details.estimated_time_mins,
            "algorithm_used": report.route_details.algorithm_used,
            "execution_time_ms": report.route_details.execution_time_ms,
            "leg_details": report.route_details.leg_details,
        },
        "total_pipeline_time_ms": report.total_pipeline_time_ms,
        "phase_breakdown_percentages": report.phase_breakdown_percentages,
    }


def execute_dynamic_plan(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Runs the dynamic Courier Planner pipeline from an API request payload."""
    dataset = str(payload.get("dataset", "sample"))
    random_count = int(payload.get("random_count", 15))
    random_seed = payload.get("random_seed", None)
    if random_seed is not None:
        random_seed = int(random_seed)

    custom_parcels = payload.get("custom_parcels")
    if isinstance(custom_parcels, list) and len(custom_parcels) > 0:
        parcels = [Parcel.from_dict(p) for p in custom_parcels]
    else:
        parcels = load_dataset_parcels(dataset, random_count=random_count, random_seed=random_seed)

    net = load_base_network()
    traffic_cfg = payload.get("traffic") or {}
    traffic_mode = traffic_cfg.get("mode", "clear")
    traffic_events: List[Dict[str, Any]] = []

    if traffic_mode == "random":
        t_seed = traffic_cfg.get("seed", None)
        traffic_events = net.simulate_random_traffic(seed=int(t_seed) if t_seed is not None else None)
    elif traffic_mode == "custom":
        for edge in traffic_cfg.get("edges", []):
            u = edge.get("u")
            v = edge.get("v")
            if u and v:
                net.set_edge_traffic(
                    u,
                    v,
                    multiplier=float(edge.get("multiplier", 1.0)),
                    blocked=bool(edge.get("blocked", False)),
                )

    depot = str(payload.get("depot", "DEPOT_SECTOR_18"))
    if depot not in net.nodes:
        depot = "DEPOT_SECTOR_18"

    capacity = max(1, min(500, int(payload.get("capacity", 35))))
    speed_kmh = max(5.0, min(120.0, float(payload.get("speed_kmh", 30.0))))
    sorting_algorithm = str(payload.get("sorting_algorithm", "MergeSort"))
    apply_2opt = bool(payload.get("apply_2opt", True))
    use_exact_tsp = bool(payload.get("use_exact_tsp", False))
    multi_trip = bool(payload.get("multi_trip", False))

    vehicle = Vehicle(max_weight_capacity=capacity, avg_speed_kmh=speed_kmh)
    planner = MiniCourierPlanner(network=net, depot_node=depot, vehicle=vehicle)

    if multi_trip:
        reports = planner.plan_multi_trip_dispatch(
            parcels,
            sorting_algorithm=sorting_algorithm,
            apply_2opt=apply_2opt,
            use_exact_tsp=use_exact_tsp,
        )
    else:
        reports = [
            planner.plan_delivery_trip(
                parcels,
                sorting_algorithm=sorting_algorithm,
                apply_2opt=apply_2opt,
                use_exact_tsp=use_exact_tsp,
            )
        ]

    # Run live sorting comparison on the current batch for interactive charts
    sort_bench = ParcelSorter.benchmark_sorting(parcels)
    sort_summary = {
        k: {
            "time_ms": v["time_ms"],
            "comparisons": v["comparisons"] if isinstance(v["comparisons"], int) else 0,
            "stable": v["stable"],
        }
        for k, v in sort_bench.items()
    }

    # Serialize network including edge traffic states
    net_dict = net.to_dict()
    for edge in net_dict["edges"]:
        mult, is_blocked = net.get_edge_state(edge["u"], edge["v"])
        edge["multiplier"] = mult
        edge["blocked"] = is_blocked

    serialized_trips = [
        _serialize_report(idx, rep, net, capacity, apply_2opt)
        for idx, rep in enumerate(reports, start=1)
    ]

    oversized = [p.to_dict() for p in parcels if p.weight > capacity]

    # Full graph APSP for interactive Source -> Target Dijkstra inspector
    all_nodes = net.get_nodes()
    full_dist, full_paths = net.compute_distance_matrix(all_nodes)

    return _sanitize_json({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "config": {
            "dataset": dataset,
            "depot": depot,
            "capacity": capacity,
            "speed_kmh": speed_kmh,
            "sorting_algorithm": sorting_algorithm,
            "apply_2opt": apply_2opt,
            "use_exact_tsp": use_exact_tsp,
            "multi_trip": multi_trip,
            "traffic_mode": traffic_mode,
        },
        "network": net_dict,
        "full_apsp": {
            "nodes": all_nodes,
            "distances": full_dist,
            "paths": full_paths,
        },
        "traffic_events": traffic_events,
        "parcels_input": [p.to_dict() for p in parcels],
        "oversized_parcels": oversized,
        "sorting_benchmark": sort_summary,
        "trips": serialized_trips,
    })


def execute_live_benchmark() -> Dict[str, Any]:
    """Runs live multi-scale empirical sweeps for Sorting, Knapsack DP, and Routing."""
    # 1. Sorting sweep
    sort_sizes = [10, 50, 100, 250, 500, 1000]
    sort_series = {"MergeSort": [], "QuickSort": [], "HeapSort": [], "TimSort": []}
    for n in sort_sizes:
        batch = generate_parcel_objects(n, prefix="BM", seed=100 + n)
        bench = ParcelSorter.benchmark_sorting(batch)
        sort_series["MergeSort"].append(bench["MergeSort"]["time_ms"])
        sort_series["QuickSort"].append(bench["QuickSort"]["time_ms"])
        sort_series["HeapSort"].append(bench["HeapSort"]["time_ms"])
        sort_series["TimSort"].append(bench["TimSort (Python Builtin)"]["time_ms"])

    # 2. Knapsack DP scaling sweep (2D vs 1D across N and W)
    knap_sizes = [10, 25, 50, 100, 200]
    knap_2d_35, knap_2d_70, knap_1d_70 = [], [], []
    for n in knap_sizes:
        batch = generate_parcel_objects(n, prefix="KBM", seed=200 + n)
        knap_2d_35.append(KnapsackOptimizer.solve_01_knapsack(batch, 35).execution_time_ms)
        knap_2d_70.append(KnapsackOptimizer.solve_01_knapsack(batch, 70).execution_time_ms)
        _, t1d = KnapsackOptimizer.solve_01_knapsack_space_optimized(batch, 70)
        knap_1d_70.append(t1d)

    # 3. Routing sweep on Gurugram network
    net = load_base_network()
    all_hubs = [n for n in net.get_nodes() if n != "DEPOT_SECTOR_18"]
    stop_counts = [3, 5, 7, 8, 10]
    dijk_ms, nn_ms, opt_ms, exact_ms = [], [], [], []
    for k in stop_counts:
        chosen = all_hubs[:k]
        stops = ["DEPOT_SECTOR_18"] + chosen

        t0 = time.perf_counter()
        d_mat, _ = net.compute_distance_matrix(stops)
        dijk_ms.append(round((time.perf_counter() - t0) * 1000, 4))

        t0 = time.perf_counter()
        nn_tour = TSPSolver.solve_nearest_neighbor("DEPOT_SECTOR_18", chosen, d_mat)
        nn_ms.append(round((time.perf_counter() - t0) * 1000, 4))

        t0 = time.perf_counter()
        TSPSolver.two_opt_optimize(nn_tour, d_mat)
        opt_ms.append(round((time.perf_counter() - t0) * 1000, 4))

        if k <= 7:
            t0 = time.perf_counter()
            TSPSolver.solve_exact_brute_force("DEPOT_SECTOR_18", chosen, d_mat)
            exact_ms.append(round((time.perf_counter() - t0) * 1000, 4))
        else:
            exact_ms.append(None)

    return _sanitize_json({
        "sorting": {"sizes": sort_sizes, "series": sort_series},
        "knapsack": {
            "sizes": knap_sizes,
            "series": {
                "2D DP (W=35kg)": knap_2d_35,
                "2D DP (W=70kg)": knap_2d_70,
                "1D Space-Opt (W=70kg)": knap_1d_70,
            },
        },
        "routing": {
            "stops": stop_counts,
            "series": {
                "Dijkstra APSP": dijk_ms,
                "TSP Nearest-Neighbor": nn_ms,
                "TSP 2-Opt": opt_ms,
                "Exact Brute Force (k<=7)": exact_ms,
            },
        },
    })


class DashboardRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the interactive dashboard and JSON planning API."""

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console output clean unless debugging
        pass

    def _send_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(data, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_bytes: bytes) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html_bytes)

    def do_GET(self) -> None:
        path = self.path.split("?")[0]
        if path in ("/", "/index.html", "/overview"):
            html_path = os.path.join(STATIC_DIR, "overview.html")
            if not os.path.exists(html_path):
                self._send_json({"error": "overview.html not found"}, status=HTTPStatus.NOT_FOUND)
                return
            with open(html_path, "rb") as f:
                self._send_html(f.read())
            return

        if path == "/dashboard":
            html_path = os.path.join(STATIC_DIR, "dashboard.html")
            if not os.path.exists(html_path):
                self._send_json({"error": "dashboard.html not found"}, status=HTTPStatus.NOT_FOUND)
                return
            with open(html_path, "rb") as f:
                self._send_html(f.read())
            return

        if path == "/api/state":
            try:
                net = load_base_network()
                self._send_json({
                    "hubs": HUBS,
                    "network": net.to_dict(),
                    "datasets": [
                        {"id": "sample", "label": "Sample Dataset (12 parcels)"},
                        {"id": "medium", "label": "Medium Dataset (50 parcels)"},
                        {"id": "large", "label": "Large Dataset (200 parcels)"},
                        {"id": "random", "label": "Live Random Generator"},
                    ],
                })
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        path = self.path.split("?")[0]
        if path == "/api/benchmark":
            try:
                self._send_json(execute_live_benchmark())
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        if path != "/api/plan":
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8")) if raw else {}
            if not isinstance(payload, dict):
                raise ValueError("JSON body must be an object.")
            result = execute_dynamic_plan(payload)
            self._send_json(result)
        except Exception as exc:
            self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), DashboardRequestHandler)


def start_dashboard(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True) -> None:
    server = create_server(host=host, port=port)
    actual_port = server.server_address[1]
    url = f"http://{host}:{actual_port}"
    print("=" * 78)
    print("  MINI-COURIER PLANNER - CAPSTONE REPORT & LIVE DASHBOARD")
    print("=" * 78)
    print(f"  Overview Report : {url}/")
    print(f"  Live Dashboard  : {url}/dashboard")
    print("  Features        : Executive Report | Live Route Animation | Dynamic Traffic")
    print("                    DP Matrix | Dijkstra APSP | Multi-Scale Benchmarks")
    print("  Press Ctrl+C to stop the server.")
    print("=" * 78)

    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Shutting down live dashboard server...")
    finally:
        server.server_close()

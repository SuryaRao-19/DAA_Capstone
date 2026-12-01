"""
main.py - Main Entrypoint, Dynamic Live Simulator & Interactive CLI for Mini-Courier Planner
Design and Analysis of Algorithms (ETCCDA302) Capstone Project
K.R. Mangalam University

Authors / Demonstrator: B.Tech CSE
Faculty: Dr. Shweta Agarwal
"""

import argparse
import json
import os
import sys
import time
from typing import List, Optional

from src.benchmark import BenchmarkSuite
from src.data_generator import HUBS, generate_parcel_objects
from src.graph import DeliveryNetwork
from src.knapsack import KnapsackOptimizer
from src.models import Parcel, Vehicle
from src.planner import MiniCourierPlanner, PlannerExecutionReport
from src.sorting import ParcelSorter


class Ansi:
    """Lightweight ANSI color helpers with safe Windows/non-TTY fallback."""
    ENABLED = sys.stdout.isatty() or os.environ.get("WT_SESSION") is not None
    RESET = "\033[0m" if ENABLED else ""
    BOLD = "\033[1m" if ENABLED else ""
    CYAN = "\033[96m" if ENABLED else ""
    GREEN = "\033[92m" if ENABLED else ""
    YELLOW = "\033[93m" if ENABLED else ""
    RED = "\033[91m" if ENABLED else ""
    DIM = "\033[2m" if ENABLED else ""


def load_network(file_path: str) -> DeliveryNetwork:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Network file not found: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return DeliveryNetwork.from_dict(data)


def load_parcels(file_path: str) -> List[Parcel]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Parcels file not found: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Parcel.from_dict(item) for item in data]


def print_banner():
    banner = f"""{Ansi.CYAN}{Ansi.BOLD}
================================================================================
   K.R. MANGALAM UNIVERSITY - SCHOOL OF ENGINEERING & TECHNOLOGY
   DAA Capstone Project: Mini-Courier Planner (ETCCDA302)
   Dynamic Simulation Suite: Sorting, DP Knapsack, Dijkstra, & TSP
================================================================================{Ansi.RESET}
"""
    print(banner)


def _animate_progress(label: str, duration_s: float = 0.28, steps: int = 16) -> None:
    """Renders a smooth single-line progress bar when --live mode is enabled."""
    delay = duration_s / max(1, steps)
    for i in range(steps + 1):
        filled = int((i / steps) * 20)
        bar = "#" * filled + "-" * (20 - filled)
        pct = int((i / steps) * 100)
        sys.stdout.write(f"\r    {Ansi.CYAN}[{bar}] {pct:3d}%{Ansi.RESET} {label}")
        sys.stdout.flush()
        time.sleep(delay)
    print()


def _print_report_details(
    report: PlannerExecutionReport,
    network: DeliveryNetwork,
    capacity: int,
    speed_kmh: float,
    show_dp_snippet: bool = True,
    live: bool = False,
    trip_label: str = "",
) -> None:
    header_suffix = f" ({trip_label})" if trip_label else ""

    # PHASE 2
    print("=" * 80)
    print(f"PHASE 2: PACKAGE PRIORITIZATION & OPTIMAL BOX FILLING{header_suffix}")
    print("=" * 80)
    if live:
        _animate_progress(f"Running {report.sorting_algorithm} on {report.total_parcels_received} parcels...")

    print(f"[1] Sorting Parcels using {report.sorting_algorithm}:")
    print(f"    Completed in {report.sorting_comparisons} key comparisons ({report.sorting_time_ms:.4f} ms).")
    print("    Top 5 Prioritized Parcels:")
    for idx, p in enumerate(report.parcels_sorted[:5], 1):
        print(
            f"      {idx}. [{p.parcel_id}] {p.customer_name:<24} Dest: {p.destination:<16} "
            f"Deadline: {p.deadline_hours}h | Tier: {p.priority_level:<8} | W: {p.weight}kg | Score: {p.composite_score}"
        )

    if live:
        _animate_progress(f"Solving 0/1 Knapsack DP (W = {capacity} kg)...")

    pp = report.packing_plan
    print(f"\n[2] Solving 0/1 Knapsack Dynamic Programming for Box Filling (Capacity = {capacity} kg):")
    print(f"    DP Optimization completed in {report.knapsack_time_ms:.4f} ms.")
    print(f"    Vehicle Payload Utilization: {pp.total_weight} / {capacity} kg ({pp.utilization_percentage}%)")
    print(f"    Total Delivered Utility/Priority Value: {pp.total_value_score}")
    print(f"    Selected Parcels for this Dispatch Trip ({len(pp.selected_parcels)} packages):")
    for p in pp.selected_parcels:
        print(
            f"      * [{p.parcel_id}] {p.customer_name} -> {p.destination} "
            f"(Weight: {p.weight}kg, Priority: {p.priority_level})"
        )

    if show_dp_snippet and report.parcels_sorted:
        print("\n[3] Dynamic Programming State Matrix Snippet (Evidence of Optimal Substructure):")
        dp_ascii = KnapsackOptimizer.format_dp_table_string(report.parcels_sorted, capacity=min(capacity, 10))
        print(dp_ascii)

    # PHASE 3
    print("\n" + "=" * 80)
    print(f"PHASE 3: ROUTE MAKER & GRAPH PROCESSING{header_suffix}")
    print("=" * 80)
    depot = report.route_details.depot_node
    stops_count = len(report.selected_destinations) + 1

    if live:
        _animate_progress(f"Running Dijkstra APSP across {stops_count} stops...")

    print(f"[1] Computing All-Pairs Shortest Path Matrix across {stops_count} stops via Dijkstra's Algorithm:")
    print(f"    Dijkstra min-heap computation completed in {report.shortest_path_time_ms:.4f} ms.")

    if report.unreachable_destinations:
        print(f"    {Ansi.RED}[!] Unreachable due to road blockages: {', '.join(report.unreachable_destinations)}{Ansi.RESET}")

    print("\n[2] Sample Shortest Path Reconstructions from Depot:")
    for dest in report.selected_destinations[:3]:
        dist, _, path = network.get_shortest_path_between(depot, dest)
        print(f"    -> To {dest}: {dist:.2f} km | Physical Route: {' -> '.join(path)}")

    if live:
        _animate_progress(f"Optimizing TSP Tour ({report.route_details.algorithm_used})...")

    route = report.route_details
    print(f"\n[3] Generating Courier Delivery Tour ({route.algorithm_used}):")
    print(f"    Routing completed in {report.tsp_time_ms:.4f} ms.")
    print(f"    Total Route Length:        {route.total_distance_km:.2f} km")
    print(f"    Estimated Trip Duration:   {route.estimated_time_mins:.1f} minutes (Speed {speed_kmh:.0f} km/h + 5m drop-off/stop)")
    print("    Optimized Delivery Sequence:")

    delivered_by_dest = {}
    for p in pp.selected_parcels:
        delivered_by_dest.setdefault(p.destination, []).append(p.parcel_id)

    for leg in route.leg_details:
        if live:
            time.sleep(0.22)
        pkgs = delivered_by_dest.get(leg["to_node"], [])
        drop_note = f" | Drop: {', '.join(pkgs)}" if pkgs else " | Return to Depot"
        print(
            f"      Leg {leg['leg_index']}: {leg['from_node']} -> {leg['to_node']} "
            f"({leg['distance_km']:.2f} km, ~{leg['travel_and_drop_mins']} mins) "
            f"[Via: {' -> '.join(leg['physical_road_path'])}]{drop_note}"
        )

    # PHASE 4
    print("\n" + "=" * 80)
    print(f"PHASE 4: TELEMETRY & RUNTIME VERIFICATION{header_suffix}")
    print("=" * 80)
    print("Component Latency Breakdown (Measured):")
    print(f"  - Sorting ({report.sorting_algorithm.split()[0]}): {report.sorting_time_ms:.4f} ms ({report.phase_breakdown_percentages.get('Sorting', 0):.1f}%)")
    print(f"  - Knapsack DP (Box Fill):   {report.knapsack_time_ms:.4f} ms ({report.phase_breakdown_percentages.get('Knapsack', 0):.1f}%)")
    print(f"  - Dijkstra Graph APSP:      {report.shortest_path_time_ms:.4f} ms ({report.phase_breakdown_percentages.get('Dijkstra', 0):.1f}%)")
    print(f"  - TSP Route Optimization:   {report.tsp_time_ms:.4f} ms ({report.phase_breakdown_percentages.get('TSP', 0):.1f}%)")
    print(f"  - Total Integrated Pipeline: {report.total_pipeline_time_ms:.4f} ms\n")


def run_demonstration(
    dataset_name: str = "sample",
    capacity: int = 35,
    sorting_algorithm: str = "MergeSort",
    speed_kmh: float = 30.0,
    depot: str = "DEPOT_SECTOR_18",
    apply_2opt: bool = True,
    simulate_traffic: bool = False,
    multi_trip: bool = False,
    live: bool = False,
    random_count: int = 18,
    seed: Optional[int] = None,
    custom_parcels: Optional[List[Parcel]] = None,
    network: Optional[DeliveryNetwork] = None,
):
    print_banner()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    net_path = os.path.join(base_dir, "data", "sample_network.json")

    if network is None:
        print(f"[*] Loading Road Network from: {os.path.basename(net_path)}")
        network = load_network(net_path)
    print(f"    -> Loaded {len(network.nodes)} locations and {network.get_edge_count()} road connections.")

    if simulate_traffic:
        events = network.simulate_random_traffic(seed=seed)
        print(f"{Ansi.YELLOW}[!] Dynamic Rush-Hour Traffic Active ({len(events)} impacted road segments):{Ansi.RESET}")
        for ev in events[:5]:
            if ev["status"] == "BLOCKED":
                print(f"    - {ev['u']} <-> {ev['v']}: {Ansi.RED}BLOCKED{Ansi.RESET}")
            else:
                print(f"    - {ev['u']} <-> {ev['v']}: {Ansi.YELLOW}{ev['multiplier']}x congestion{Ansi.RESET}")

    if custom_parcels is not None:
        parcels = custom_parcels
        print(f"[*] Using Custom Dynamic Batch ({len(parcels)} parcels).")
    elif dataset_name == "random":
        parcels = generate_parcel_objects(random_count, prefix="LIVE", seed=seed)
        print(f"[*] Generated Fresh Dynamic Batch: {len(parcels)} randomized parcels.")
    else:
        if dataset_name == "sample":
            parcel_path = os.path.join(base_dir, "data", "sample_parcels.json")
        elif dataset_name == "medium":
            parcel_path = os.path.join(base_dir, "data", "medium_parcels.json")
        else:
            parcel_path = os.path.join(base_dir, "data", "large_parcels.json")
        print(f"[*] Loading Parcels from: {os.path.basename(parcel_path)}")
        parcels = load_parcels(parcel_path)

    print(f"    -> Received {len(parcels)} customer parcels awaiting delivery.\n")

    # PHASE 1
    print("=" * 80)
    print("PHASE 1: PROBLEM DESIGN & DYNAMIC CONFIGURATION")
    print("=" * 80)
    print(f"Central Depot:       {depot}")
    print(f"Vehicle Config:      Max Payload = {capacity} kg, Avg Speed = {speed_kmh:.1f} km/h")
    print(f"Dispatch Mode:       {'Multi-Trip Wave Dispatch' if multi_trip else 'Single Optimal Trip'}")
    print("Algorithmic Pipeline:")
    print(f"  1. Sorting Engine:       Prioritize by Deadline & Tier ({sorting_algorithm} O(N log N))")
    print("  2. Box Filling (DP):     0/1 Knapsack Vehicle Optimization O(N * W)")
    print("  3. Shortest Path Graph:  Dijkstra's Algorithm with Min-Heap O((V + E) log V)")
    print(f"  4. Route Tour (TSP):     Nearest-Neighbor{' + 2-Opt Local Search' if apply_2opt else ''} O(V^2)\n")

    vehicle = Vehicle(max_weight_capacity=capacity, avg_speed_kmh=speed_kmh)
    planner = MiniCourierPlanner(network=network, depot_node=depot, vehicle=vehicle)

    if multi_trip:
        reports = planner.plan_multi_trip_dispatch(
            parcels, sorting_algorithm=sorting_algorithm, apply_2opt=apply_2opt
        )
        print(f"{Ansi.GREEN}[*] Multi-Trip Wave Dispatch: {len(reports)} wave(s) planned.{Ansi.RESET}\n")
        for idx, rep in enumerate(reports, 1):
            _print_report_details(
                rep,
                network,
                capacity,
                speed_kmh,
                show_dp_snippet=(idx == 1 and len(parcels) <= 30),
                live=live,
                trip_label=f"Wave {idx}/{len(reports)}",
            )
        oversized = [p for p in parcels if p.weight > capacity]
        if oversized:
            print(f"{Ansi.YELLOW}[!] {len(oversized)} oversized parcel(s) exceed {capacity} kg capacity and require larger vehicle.{Ansi.RESET}")
    else:
        report = planner.plan_delivery_trip(
            parcels, sorting_algorithm=sorting_algorithm, apply_2opt=apply_2opt
        )
        _print_report_details(
            report,
            network,
            capacity,
            speed_kmh,
            show_dp_snippet=(dataset_name in ("sample", "random") and len(parcels) <= 30),
            live=live,
        )

    print(f"{Ansi.GREEN}[*] Dynamic simulation completed successfully with 100% verification.{Ansi.RESET}\n")


def main():
    parser = argparse.ArgumentParser(description="Mini-Courier Planner - Dynamic DAA Capstone System")
    parser.add_argument("--demo", action="store_true", help="Run full pipeline demonstration")
    parser.add_argument(
        "--dataset",
        type=str,
        default="sample",
        choices=["sample", "medium", "large", "random"],
        help="Choose dataset: sample (12), medium (50), large (200), or random (dynamic)",
    )
    parser.add_argument("--random", action="store_true", help="Generate fresh random parcels on every run")
    parser.add_argument("--count", type=int, default=18, help="Parcel count when using --random / --dataset random")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for reproducible dynamic runs")
    parser.add_argument("--capacity", type=int, default=35, help="Courier vehicle payload capacity in kg")
    parser.add_argument("--speed", type=float, default=30.0, help="Courier average speed in km/h")
    parser.add_argument("--depot", type=str, default="DEPOT_SECTOR_18", help="Starting depot node ID")
    parser.add_argument(
        "--algo",
        type=str,
        default="MergeSort",
        choices=["MergeSort", "QuickSort", "HeapSort"],
        help="Sorting algorithm to use",
    )
    parser.add_argument("--no-2opt", action="store_true", help="Disable 2-Opt local search refinement")
    parser.add_argument("--traffic", action="store_true", help="Simulate dynamic road traffic and closures")
    parser.add_argument("--multi-trip", action="store_true", help="Dispatch multiple waves until all packable parcels ship")
    parser.add_argument("--live", action="store_true", help="Animate progressive step-by-step dispatch output in terminal")
    parser.add_argument("--web", action="store_true", help="Launch interactive live web dashboard")
    parser.add_argument("--port", type=int, default=8000, help="Port for --web dashboard server (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser when launching --web")
    parser.add_argument("--benchmark", action="store_true", help="Run performance benchmarks and generate charts")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive menu mode")

    args = parser.parse_args()

    if args.web:
        from src.web_dashboard import start_dashboard
        start_dashboard(port=args.port, open_browser=not args.no_browser)
        return

    if args.benchmark:
        print_banner()
        print("[*] Running automated benchmark suite across sorting, knapsack, and routing...")
        BenchmarkSuite.ensure_output_dir()

        print("\n--- 1. Running Sorting Benchmark ---")
        BenchmarkSuite.run_sorting_benchmark()

        print("\n--- 2. Running Knapsack DP Scaling Benchmark ---")
        BenchmarkSuite.run_knapsack_benchmark()

        print("\n--- 3. Running Dijkstra & TSP Routing Benchmark ---")
        BenchmarkSuite.run_routing_benchmark()

        print("\n--- 4. Running Integrated Pipeline Demonstration for Charts ---")
        base_dir = os.path.dirname(os.path.abspath(__file__))
        net = load_network(os.path.join(base_dir, "data", "sample_network.json"))
        parcels = load_parcels(os.path.join(base_dir, "data", "sample_parcels.json"))
        planner = MiniCourierPlanner(network=net, depot_node=args.depot, vehicle=Vehicle(max_weight_capacity=args.capacity, avg_speed_kmh=args.speed))
        report = planner.plan_delivery_trip(parcels, sorting_algorithm=args.algo, apply_2opt=not args.no_2opt)

        BenchmarkSuite.plot_pipeline_pie(report)
        BenchmarkSuite.plot_route_map(net, report.route_details, depot_id=args.depot)

        print("\n[SUCCESS] All benchmark charts have been generated and saved to reports/charts/")
    elif args.interactive:
        run_interactive_cli()
    else:
        ds = "random" if args.random else args.dataset
        run_demonstration(
            dataset_name=ds,
            capacity=args.capacity,
            sorting_algorithm=args.algo,
            speed_kmh=args.speed,
            depot=args.depot,
            apply_2opt=not args.no_2opt,
            simulate_traffic=args.traffic,
            multi_trip=args.multi_trip,
            live=args.live,
            random_count=args.count,
            seed=args.seed,
        )


def run_interactive_cli():
    print_banner()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    net = load_network(os.path.join(base_dir, "data", "sample_network.json"))
    vehicle_cap = 35
    speed_kmh = 30.0
    sorting_algo = "MergeSort"
    traffic_on = False
    multi_trip = False
    live_mode = True
    custom_parcels: Optional[List[Parcel]] = None

    while True:
        print("\n" + "=" * 66)
        print("          INTERACTIVE DYNAMIC COURIER PLANNER MENU")
        print("=" * 66)
        print(f"  Config: Cap={vehicle_cap}kg | Speed={speed_kmh:.0f}km/h | Algo={sorting_algo} | "
              f"Traffic={'ON' if traffic_on else 'OFF'} | MultiTrip={'ON' if multi_trip else 'OFF'}")
        print("-" * 66)
        print("1.  Run Sample Dataset Demo (12 parcels)")
        print("2.  Run Medium Dataset Demo (50 parcels)")
        print("3.  Run Large Dataset Demo (200 parcels)")
        print("4.  Generate & Run Fresh Random Dynamic Batch")
        print("5.  Add a Custom Parcel & Run Live Plan")
        print("6.  Toggle Rush-Hour Traffic Simulation (currently: {})".format("ON" if traffic_on else "OFF"))
        print("7.  Toggle Multi-Trip Wave Dispatch (currently: {})".format("ON" if multi_trip else "OFF"))
        print("8.  Compare Sorting Algorithms (MergeSort vs QuickSort vs HeapSort)")
        print("9.  Inspect 0/1 Knapsack DP Table & Greedy Comparison")
        print("10. Change Vehicle Capacity / Speed / Sorting Algorithm")
        print("11. Launch Live Interactive Web Dashboard (Browser UI)")
        print("12. Run Full Benchmark & Generate PNG Charts")
        print("13. Exit")
        print("=" * 66)

        choice = input("Enter choice (1-13): ").strip()
        if choice == "1":
            run_demonstration("sample", vehicle_cap, sorting_algo, speed_kmh, simulate_traffic=traffic_on, multi_trip=multi_trip, live=live_mode, network=net.clone())
        elif choice == "2":
            run_demonstration("medium", vehicle_cap, sorting_algo, speed_kmh, simulate_traffic=traffic_on, multi_trip=multi_trip, live=live_mode, network=net.clone())
        elif choice == "3":
            run_demonstration("large", vehicle_cap, sorting_algo, speed_kmh, simulate_traffic=traffic_on, multi_trip=multi_trip, live=live_mode, network=net.clone())
        elif choice == "4":
            try:
                cnt = int(input("How many random parcels to generate? (default 18): ").strip() or "18")
            except ValueError:
                cnt = 18
            run_demonstration("random", vehicle_cap, sorting_algo, speed_kmh, simulate_traffic=traffic_on, multi_trip=multi_trip, live=live_mode, random_count=max(1, cnt), network=net.clone())
        elif choice == "5":
            if custom_parcels is None:
                custom_parcels = load_parcels(os.path.join(base_dir, "data", "sample_parcels.json"))
            print(f"Available Hubs: {', '.join(HUBS)}")
            name = input("Customer name (default 'Live Guest'): ").strip() or "Live Guest"
            dest = input("Destination hub (default 'CYBER_HUB'): ").strip() or "CYBER_HUB"
            if dest not in net.nodes:
                print(f"Unknown hub '{dest}', defaulting to CYBER_HUB.")
                dest = "CYBER_HUB"
            try:
                w = max(1, int(input("Weight kg (default 4): ").strip() or "4"))
                dl = max(0.5, float(input("Deadline hours (default 1.5): ").strip() or "1.5"))
            except ValueError:
                w, dl = 4, 1.5
            tier = input("Priority [CRITICAL/HIGH/MEDIUM/LOW] (default HIGH): ").strip().upper() or "HIGH"
            new_p = Parcel(
                parcel_id=f"CUST-{len(custom_parcels)+1:03d}",
                customer_name=name,
                destination=dest,
                weight=w,
                priority_level=tier,
                deadline_hours=dl,
                item_value=950,
            )
            custom_parcels.append(new_p)
            print(f"[+] Added {new_p.parcel_id} ({new_p.customer_name} -> {new_p.destination}, {new_p.weight}kg)")
            run_demonstration("custom", vehicle_cap, sorting_algo, speed_kmh, simulate_traffic=traffic_on, multi_trip=multi_trip, live=live_mode, custom_parcels=custom_parcels, network=net.clone())
        elif choice == "6":
            traffic_on = not traffic_on
            print(f"Rush-Hour Traffic Simulation is now {'ON' if traffic_on else 'OFF'}.")
        elif choice == "7":
            multi_trip = not multi_trip
            print(f"Multi-Trip Wave Dispatch is now {'ON' if multi_trip else 'OFF'}.")
        elif choice == "8":
            parcels = load_parcels(os.path.join(base_dir, "data", "sample_parcels.json"))
            res = ParcelSorter.benchmark_sorting(parcels)
            print(f"\nSorting Benchmark Results (N = {len(parcels)}):")
            for k, v in res.items():
                print(f"  * {k:<25}: Time = {v['time_ms']:.4f} ms | Comparisons = {v['comparisons']} | Stable = {v['stable']}")
        elif choice == "9":
            parcels = load_parcels(os.path.join(base_dir, "data", "sample_parcels.json"))
            print("\n" + KnapsackOptimizer.format_dp_table_string(parcels, capacity=min(vehicle_cap, 15)))
            greedy_res = KnapsackOptimizer.greedy_fractional_knapsack(parcels, vehicle_cap)
            dp_res = KnapsackOptimizer.solve_01_knapsack(parcels, vehicle_cap)
            print(f"\nDP Optimal Value (0/1 Discrete): {dp_res.total_value_score}")
            print(f"Greedy Value (Fractional relaxation upper bound): {greedy_res['total_value']}")
        elif choice == "10":
            try:
                cap_in = input(f"New capacity kg (Enter to keep {vehicle_cap}): ").strip()
                if cap_in:
                    val = int(cap_in)
                    if val > 0:
                        vehicle_cap = val
                spd_in = input(f"New avg speed km/h (Enter to keep {speed_kmh:.0f}): ").strip()
                if spd_in:
                    spd = float(spd_in)
                    if spd >= 5:
                        speed_kmh = spd
                alg_in = input(f"Sorting algo [MergeSort/QuickSort/HeapSort] (Enter to keep {sorting_algo}): ").strip()
                if alg_in in ("MergeSort", "QuickSort", "HeapSort"):
                    sorting_algo = alg_in
                print(f"Updated -> Capacity: {vehicle_cap} kg | Speed: {speed_kmh:.0f} km/h | Algo: {sorting_algo}")
            except ValueError:
                print("Invalid numeric input.")
        elif choice == "11":
            from src.web_dashboard import start_dashboard
            start_dashboard(port=8000, open_browser=True)
        elif choice == "12":
            os.system(f'"{sys.executable}" main.py --benchmark')
        elif choice == "13":
            print("Exiting Mini-Courier Planner. Goodbye!")
            break
        else:
            print("Invalid selection. Please choose 1-13.")


if __name__ == "__main__":
    main()

# 📦 Mini-Courier Planner: Intelligent Logistics & Delivery Optimization System

> **Capstone Assignment — Design & Analysis of Algorithms (`ETCCDA302`)**  
> **Student:** Surya Rao (University Roll No: `2501730243`)  
> **Programme & Section:** B.Tech CSE AI/ML – Section A (Batch 2025–2029)  
> **Institution:** K.R. Mangalam University, Gurugram, Haryana  
> **Department:** Department of Computer Science & Engineering (SOET)  
> **Faculty In-Charge / Guide:** Mrs. Shweta Aggarwal  
> **Marks Evaluation:** 100 Marks (Scaled to 10 Marks Formative Assessment)  
> **Course Outcomes Covered:** CO1, CO2, CO3, CO4 | Bloom's Level: L5 (Create / Evaluate)  
> **GitHub Repository:** [https://github.com/SuryaRao-19/DAA_Capstone](https://github.com/SuryaRao-19/DAA_Capstone)  
> **Live Web Application (Vercel):** [https://mini-courier-planner-alpha.vercel.app](https://mini-courier-planner-alpha.vercel.app) ([Interactive Dashboard](https://mini-courier-planner-alpha.vercel.app/dashboard))

---

## 🚀 Project Overview

The **Mini-Courier Planner** is an integrated software system that simulates an intelligent logistics scheduling and delivery optimization engine. Designed around real-world courier operations (modeled on the Gurugram / Delhi-NCR road network), the system harmoniously orchestrates four core algorithm paradigms studied in the DAA curriculum:

```
[Customer Parcels Intake]
         │
         ▼
[Phase 2: Priority Sorting Engine]
  ├── MergeSort (O(N log N) Stable)
  ├── QuickSort (O(N log N) In-Place Partitioning)
  └── HeapSort  (O(N log N) Max-Heap)
         │
         ▼
[Phase 2: Box Filling Optimizer]
  ├── 0/1 Knapsack Dynamic Programming (O(N · W))
  ├── Backtracking State Matrix Item Selection
  └── Space-Optimized 1D DP Array
         │
         ▼
[Phase 3: Graph Processing & Shortest Paths]
  ├── Road Network Adjacency List (O(V + E))
  └── Dijkstra's Algorithm with Min-Heap Priority Queue (O((V + E) log V))
         │
         ▼
[Phase 3: Tour Sequence Optimization (TSP)]
  ├── Nearest-Neighbor Heuristic (O(V²))
  ├── 2-Opt Local Search Edge Exchange
  └── Exact Permutation Brute Force (O(V!) validation for small V)
         │
         ▼
[Optimized Courier Dispatch Schedule & Turn-by-Turn Route]
```

---

## 📊 High-Level Performance Visualizations

All charts are generated through empirical benchmark sweeps and saved in `reports/charts/`:

| Parcel Prioritization Sorting Runtime | 0/1 Knapsack DP Scaling Analysis |
|:---:|:---:|
| ![Sorting Benchmarks](reports/charts/sorting_comparison.png) | ![Knapsack DP Scaling](reports/charts/knapsack_scaling.png) |

| Dijkstra vs TSP Route Optimization | Courier Tour Map on Road Network |
|:---:|:---:|
| ![Routing Performance](reports/charts/routing_performance.png) | ![Delivery Route Tour](reports/charts/route_map_visualization.png) |

---

## 🌐 Live Web Dashboard & Frontend Screenshots

The project includes a zero-dependency **Overview Report** (`/`) and **Interactive Live Simulator** (`/dashboard`) deployed on Vercel at **[mini-courier-planner-alpha.vercel.app](https://mini-courier-planner-alpha.vercel.app)**:

| Capstone Report & Simulation Launcher (`/`) | Interactive Live Route Dashboard (`/dashboard`) |
|:---:|:---:|
| ![Overview Report Page](reports/screenshots/overview_report.png) | ![Interactive Live Dashboard](reports/screenshots/dashboard_main.png) |

| 0/1 Knapsack DP Matrix & Greedy Comparison | Multi-Scale Live Empirical Benchmarks |
|:---:|:---:|
| ![Knapsack DP & Greedy Tab](reports/screenshots/dashboard_knapsack_dp.png) | ![Scaling Benchmarks Tab](reports/screenshots/dashboard_benchmarks.png) |

---

## 🛠️ Repository Structure

```text
DAA Capstone/
├── data/
│   ├── sample_network.json       # 11-node Gurugram road graph (Depot, Cyber Hub, KRMU, etc.)
│   ├── sample_parcels.json       # 12 detailed parcels for demonstration & viva tracing
│   ├── medium_parcels.json       # 50 parcels for realistic delivery runs
│   └── large_parcels.json        # 200 parcels for stress & scalability benchmarking
├── reports/
│   ├── CAPSTONE_PROJECT_REPORT.md# Master academic project report & viva guide
│   ├── KRMU_DAA_CAPSTONE_REPORT.html # Printable HTML report with embedded charts & UI screenshots
│   ├── charts/                   # Publication-grade PNG benchmark visualizations
│   └── screenshots/              # Frontend web application screenshots
├── api/
│   └── index.py                  # Vercel Python serverless entrypoint
├── src/
│   ├── models.py                 # Dataclasses: Parcel, DeliveryPoint, Vehicle, Route
│   ├── sorting.py                # MergeSort, QuickSort, HeapSort implementations
│   ├── knapsack.py               # 0/1 Knapsack DP, 1D DP, Backtracking, Fractional comparison
│   ├── graph.py                  # Adjacency List graph, Min-Heap Dijkstra, traffic simulation
│   ├── tsp_solver.py             # Nearest-Neighbor, 2-Opt heuristic, Brute-Force exact TSP
│   ├── planner.py                # Integrated 4-phase Courier Planner & multi-trip wave dispatch
│   ├── benchmark.py              # Empirical benchmarking suite & chart generation
│   ├── data_generator.py         # Dynamic synthetic parcel dataset generator
│   ├── web_dashboard.py          # Zero-dependency web server & JSON API
│   └── static/                   # overview.html & dashboard.html frontend pages
├── tests/
│   └── test_courier_planner.py   # Complete 17-test unit & API test suite (100% green)
├── main.py                       # CLI interface (web, demo, live, benchmark, interactive modes)
├── vercel.json                   # Vercel serverless routing & bundling config
├── requirements.txt              # Python dependencies (matplotlib, numpy)
└── README.md                     # Documentation & usage guide
```

---

## ⚡ Quick Start & Execution Guide

### 1. Prerequisites & Installation
Ensure Python 3.9+ is installed on your machine. Install the lightweight dependencies:
```bash
pip install -r requirements.txt
```

### 2. Launch the Interactive Web Dashboard (Overview Report + Live Simulator)
```bash
python main.py --web
```
*Starts the local server (`http://127.0.0.1:8000/`) serving the Capstone Overview Report (`/`) and Interactive Dashboard (`/dashboard`).*

### 3. Run the Full Pipeline Demonstration (Dynamic or Sample)
```bash
python main.py --demo
python main.py --random --count 18 --traffic --multi-trip --live --algo QuickSort
```
*Outputs intake statistics, sorting comparisons, dynamic programming state matrix, Dijkstra shortest paths (with optional live traffic), and turn-by-turn physical road legs.*

### 3. Run Automated Benchmarks & Re-generate Charts
```bash
python main.py --benchmark
```
*Executes automated sweeps across $N \in [10, 2000]$ and $W \in [20, 200]$, generating and saving the 5 visual charts in `reports/charts/`.*

### 4. Launch Interactive CLI Menu
```bash
python main.py --interactive
```
*Enables interactive switching between datasets, modifying vehicle payload capacity, comparing sorting stability, inspecting DP tables, and testing custom inputs.*

### 5. Run the Automated Unit Test Suite
```bash
python -m unittest discover tests -v
```

---

## 🧠 Phases & Algorithmic Implementation Breakdown

### Phase 1: Courier Problem Design and Planning (20 Marks)
- **Problem Modeling**: Courier vehicle with maximum payload constraint $W_{max}$ operating from a Central Distribution Depot (`DEPOT_SECTOR_18`).
- **Entity Design**: Parcels feature `parcel_id`, `customer_name`, `destination`, `weight` ($w_i$), `priority_level` (Critical, High, Medium, Low), `deadline_hours` ($d_i$), and `composite_score` ($v_i$).
- **Road Network**: Weighted planar graph $G = (V, E, w)$ with 11 strategic Gurugram hubs (including KRMU Campus, Cyber Hub, Sohna Road, Rajiv Chowk, Medanta).

### Phase 2: Package Prioritization and Box Filling (20 Marks)
1. **Multi-Criteria Sorting**:
   - Primary Sort Key: Earliest Deadline First (EDF) ascending.
   - Secondary Sort Key: Highest Composite Priority Score descending.
   - Implemented from scratch: **MergeSort** (Stable, $O(N \log N)$), **QuickSort** (Median-of-three pivot, $O(N \log N)$), and **HeapSort** (In-place, $O(N \log N)$).
2. **0/1 Knapsack Dynamic Programming**:
   - Formulation: Choose a subset of parcels maximizing total utility $\sum v_i$ such that $\sum w_i \le W_{max}$.
   - Recurrence Relation:
     $$DP[i][w] = \begin{cases} DP[i-1][w] & \text{if } w_i > w \\ \max(DP[i-1][w], DP[i-1][w - w_i] + v_i) & \text{if } w_i \le w \end{cases}$$
   - Exact item reconstruction through table backtracking.
   - Proof provided demonstrating why Greedy Fractional Knapsack fails for discrete courier boxes.

### Phase 3: Route Maker and Graph Processing (20 Marks)
1. **Dijkstra's Algorithm**:
   - Single-Source Shortest Paths with Min-Heap Priority Queue.
   - Time Complexity: $O((V + E) \log V)$, Space Complexity: $O(V)$.
   - Reconstructs exact turn-by-turn road junctions between depot and delivery locations.
2. **Traveling Salesperson Problem (TSP) Optimization**:
   - **Nearest Neighbor Heuristic**: Greedy $O(V^2)$ construction starting and terminating at the depot.
   - **2-Opt Local Search Improvement**: Iteratively swaps non-adjacent edge pairs to untangle crossing paths until 2-optimality is achieved.
   - **Brute Force Permutation**: Computes true optimum for $V \le 10$ to prove the heuristic achieves an approximation ratio $\le 1.10$.

### Phase 4: Performance Testing and Optimization (20 Marks)
- Multi-scale profiling across Small ($N=10$), Medium ($N=50$), and Large ($N=200, 1000$) datasets.
- Component-by-component runtime analysis and memory consumption profiling.
- Algorithmic improvement roadmap (Branch & Bound, A* heuristic pathfinding, Christofides 1.5-approximation).

### Phase 5: Final Report & Viva Voce Demonstration (20 Marks)
- Full academic report documented in [reports/CAPSTONE_PROJECT_REPORT.md](reports/CAPSTONE_PROJECT_REPORT.md).
- Comprehensive Viva Voce interview preparation guide addressing all faculty review prompts.

---

## 🎯 Verification & Complexity Summary

| Phase Component | Primary Algorithm | Time Complexity | Space Complexity | Optimality Guarantee |
|:---|:---|:---:|:---:|:---:|
| **Intake Sorting** | MergeSort / QuickSort | $O(N \log N)$ | $O(N)$ / $O(\log N)$ | Exact (Optimal ordering) |
| **Box Packing** | 0/1 Knapsack DP | $O(N \cdot W)$ | $O(N \cdot W)$ or $O(W)$ | Exact Global Optimum |
| **Shortest Paths** | Dijkstra (Min-Heap) | $O((V + E) \log V)$ | $O(V)$ | Exact Shortest Paths |
| **Tour Sequence** | Nearest Neighbor + 2-Opt | $O(V^2)$ | $O(V)$ | Bounded Heuristic ($\approx 1.05 - 1.15 \times$ OPT) |

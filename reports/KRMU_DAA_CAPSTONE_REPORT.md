# K.R. MANGALAM UNIVERSITY
### SCHOOL OF ENGINEERING & TECHNOLOGY
**Department of Computer Science & Engineering**  
**Sohna Road, Gurugram, Haryana - 122103**

---

<br>

```
========================================================================================
                               CAPSTONE PROJECT REPORT
                     DESIGN & ANALYSIS OF ALGORITHMS (ETCCDA302)
========================================================================================

    PROJECT TITLE : MINI-COURIER PLANNER
                    An Integrated System for Package Prioritization, Box Filling,
                    and Route Optimization

    SUBMITTED TO  : Mrs. Shweta Aggarwal
                    Associate Professor / Faculty of DAA
                    School of Engineering & Technology
                    K.R. Mangalam University

    SUBMITTED BY  : Surya Rao
    ROLL NUMBER   : 2501730243
    PROGRAMME     : B.Tech Computer Science & Engineering
    SEMESTER      : V (Fifth Semester)
    ACADEMIC YEAR : 2026 – 2027
    SUBMISSION    : Zosima Platform / GitHub Submission

========================================================================================
```

<br>
<br>

---

## CANDIDATE'S DECLARATION

I hereby declare that the work presented in this Capstone Project Report titled **"Mini-Courier Planner"** submitted to the Department of Computer Science & Engineering, **K.R. Mangalam University**, Gurugram, is an authentic record of my own work carried out under the supervision and guidance of **Mrs. Shweta Aggarwal**.

The code, algorithm implementations, numerical traces, and documentation have been prepared in compliance with the academic integrity guidelines of the University.

<br>

**Student Signature:** ___________________________  
**Student Name:** Surya Rao  
**Roll Number:** 2501730243  
**Date:** November 27, 2026  

---

## CERTIFICATE OF APPROVAL

This is to certify that the Capstone Project titled **"Mini-Courier Planner"** submitted by **Surya Rao** (Roll No: **2501730243**) in partial fulfillment of the requirements for the award of the degree of **Bachelor of Technology in Computer Science & Engineering** from **K.R. Mangalam University**, Gurugram, is a bona fide record of the work carried out under my supervision.

The project demonstrates satisfactory implementation, algorithm analysis, working traces, and performance evaluation as prescribed in the curriculum of **Design & Analysis of Algorithms (`ETCCDA302`)**.

<br>
<br>

**Mrs. Shweta Aggarwal**  
Faculty In-Charge / Project Evaluator  
School of Engineering & Technology  
K.R. Mangalam University, Gurugram  

---

# SECTION 1: PROJECT OVERVIEW & BASIC CONCEPT

### Q1: What is the Mini-Courier Planner, and what problem does it solve?
**Answer:**  
In real-world logistics (such as Amazon, Delhivery, or BlueDart), a delivery warehouse receives hundreds of parcels every morning. The delivery manager has two main constraints:
1. **Vehicle Payload Limit**: A courier van or bike can only carry a fixed total weight (e.g., 35 kg). It cannot carry everything at once.
2. **Delivery Deadlines**: Some packages are critical (medicine, urgent business contracts) and must arrive in 1 to 2 hours, while standard packages can wait up to 8 hours.
3. **Route Distance**: Driving randomly wastes fuel and time. The courier needs an ordered route that visits every selected customer location and returns to the warehouse (depot) with the shortest possible road distance.

The **Mini-Courier Planner** is a clean Python program that automates this entire decision process. It connects four algorithms learned in class into a single workflow:
- **MergeSort** $\rightarrow$ Ranks parcels by urgency and priority.
- **0/1 Knapsack (Dynamic Programming)** $\rightarrow$ Selects the best combination of parcels to fill the delivery vehicle without exceeding capacity.
- **Dijkstra’s Algorithm** $\rightarrow$ Calculates the shortest driving distance between all delivery hubs on the city road map.
- **Nearest-Neighbor TSP with 2-Opt** $\rightarrow$ Organizes the delivery stops into an efficient turn-by-turn round trip.

---

### Q2: What are the inputs, parcel attributes, and city network used?
**Answer:**  
The system uses realistic data modeled around Gurugram and the K.R. Mangalam University campus:

1. **Central Warehouse (Depot)**: Located at `DEPOT_SECTOR_18` (Sector 18 Industrial Area, Gurugram).
2. **Delivery Vehicle**: A delivery van with a maximum capacity of **$W = 35\text{ kg}$** and average city speed of $30\text{ km/h}$.
3. **Parcel Attributes**:
   - `parcel_id`: Unique identifier (e.g., `PKG-101`)
   - `customer_name`: Name of recipient
   - `destination`: Delivery hub (e.g., `KRMU_CAMPUS`, `CYBER_HUB`, `MEDANTA_MEDICITY`)
   - `weight`: Weight in kilograms ($w_i$)
   - `deadline_hours`: Maximum hours within which delivery is required ($d_i$)
   - `priority_level`: Urgency tier (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`)
   - `composite_score`: Priority score combining the urgency tier and deadline:
     $$\text{Score} = \text{Tier Weight} + (0.1 \times \text{Item Value}) + \left(\frac{200}{\max(0.5, \text{Deadline})}\right)$$

4. **Road Map (11 Key Gurugram Locations)**:
   - `DEPOT_SECTOR_18` (Depot)
   - `UDYOG_VIHAR`
   - `CYBER_HUB`
   - `IFFCO_CHOWK`
   - `SECTOR_29`
   - `GOLF_COURSE_ROAD`
   - `RAJIV_CHOWK`
   - `MEDANTA_MEDICITY`
   - `SOHNA_ROAD`
   - `KRMU_CAMPUS`
   - `MANESAR_HUB`

---

### Q3: How do the four algorithms work together in one system?
**Answer:**  
The algorithms execute sequentially in a 4-step pipeline:

```
Step 1: All incoming parcels are sorted by deadline (Earliest Deadline First) using MergeSort.
        │
        ▼
Step 2: The sorted list enters 0/1 Knapsack Dynamic Programming.
        DP selects the subset of packages that maximizes total priority value within 35 kg.
        │
        ▼
Step 3: Unique destination hubs of the packed parcels are extracted.
        Dijkstra's Algorithm finds the shortest driving distance between every pair of stops.
        │
        ▼
Step 4: The distance table is passed to the TSP Solver (Nearest Neighbor + 2-Opt).
        It creates the fastest loop starting at the Depot, visiting all stops, and returning to the Depot.
```

---

# SECTION 2: PRIORITIZATION & BOX FILLING (PHASE 2 WORKING)

### Q4: How are parcels sorted, and why is MergeSort preferred?
**Answer:**  
Parcels must be sorted using two criteria:
- **Primary Key**: Earliest delivery deadline first (ascending order: $1.0\text{h} \rightarrow 1.5\text{h} \rightarrow 2.0\text{h} \dots$).
- **Secondary Key**: Highest composite priority score first (descending order) to break any ties when two parcels have identical deadlines.

**Why MergeSort was chosen**:
1. **Guaranteed $O(N \log N)$**: Unlike QuickSort, which can degrade to $O(N^2)$ in the worst case (e.g., if already sorted), MergeSort always finishes in $O(N \log N)$ time.
2. **Stability**: MergeSort is **stable**. If two parcels arrive with the exact same deadline and score, MergeSort preserves their original arrival order. QuickSort and HeapSort are unstable and may swap them.

---

### Q5: Show the actual sorting working on the 12 sample parcels.
**Answer:**  
Here is the input of 12 parcels and the resulting sorted list produced by MergeSort:

#### Input Parcels (Unsorted):
| ID | Customer | Destination | Weight | Deadline | Tier | Score |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| `PKG-101` | Dr. Ramesh Verma | `KRMU_CAMPUS` | 8 kg | 1.5 hrs | CRITICAL | 1253.33 |
| `PKG-102` | Aarav Sharma | `CYBER_HUB` | 5 kg | 2.0 hrs | HIGH | 675.00 |
| `PKG-103` | Ananya Sen | `GOLF_COURSE_ROAD` | 12 kg | 3.0 hrs | HIGH | 661.67 |
| `PKG-104` | Medanta Pharmacy | `MEDANTA_MEDICITY` | 6 kg | 1.0 hr | CRITICAL | 1350.00 |
| `PKG-105` | Rohan Mehra | `SECTOR_29` | 4 kg | 4.0 hrs | MEDIUM | 295.00 |
| `PKG-106` | Pooja Gupta | `UDYOG_VIHAR` | 7 kg | 2.5 hrs | HIGH | 640.00 |
| `PKG-107` | Vikram Malhotra | `SOHNA_ROAD` | 10 kg | 5.0 hrs | MEDIUM | 290.00 |
| `PKG-108` | Auto Parts Co. | `MANESAR_HUB` | 15 kg | 8.0 hrs | LOW | 155.00 |
| `PKG-109` | Sneha Roy | `IFFCO_CHOWK` | 3 kg | 1.5 hrs | CRITICAL | 1243.33 |
| `PKG-110` | Aditya Kapoor | `RAJIV_CHOWK` | 9 kg | 4.5 hrs | MEDIUM | 284.44 |
| `PKG-111` | Sunita Joshi | `CYBER_HUB` | 2 kg | 6.0 hrs | LOW | 113.33 |
| `PKG-112` | KRMU Admissions | `KRMU_CAMPUS` | 5 kg | 2.0 hrs | HIGH | 685.00 |

#### Output of MergeSort (Prioritized Order):
1. **`PKG-104`** (Medanta, 6 kg, Deadline: **1.0h**, Score: 1350.00) $\rightarrow$ *Most urgent*
2. **`PKG-101`** (KRMU Campus, 8 kg, Deadline: **1.5h**, Score: 1253.33)
3. **`PKG-109`** (IFFCO Chowk, 3 kg, Deadline: **1.5h**, Score: 1243.33)
4. **`PKG-112`** (KRMU Campus, 5 kg, Deadline: **2.0h**, Score: 685.00)
5. **`PKG-102`** (Cyber Hub, 5 kg, Deadline: **2.0h**, Score: 675.00)
6. **`PKG-106`** (Udyog Vihar, 7 kg, Deadline: **2.5h**, Score: 640.00)
7. **`PKG-103`** (Golf Course Rd, 12 kg, Deadline: **3.0h**, Score: 661.67)
8. **`PKG-105`** (Sector 29, 4 kg, Deadline: **4.0h**, Score: 295.00)
9. **`PKG-110`** (Rajiv Chowk, 9 kg, Deadline: **4.5h**, Score: 284.44)
10. **`PKG-107`** (Sohna Road, 10 kg, Deadline: **5.0h**, Score: 290.00)
11. **`PKG-111`** (Cyber Hub, 2 kg, Deadline: **6.0h**, Score: 113.33)
12. **`PKG-108`** (Manesar Hub, 15 kg, Deadline: **8.0h**, Score: 155.00) $\rightarrow$ *Least urgent*

---

### Q6: How does 0/1 Knapsack Dynamic Programming work for box filling?
**Answer:**  
Once parcels are prioritized, we must pack as much utility/priority as possible into a delivery vehicle that can hold at most **$W = 35\text{ kg}$**.

We define a 2D table $DP[i][w]$, where:
- $i$ = considering the first $i$ prioritized parcels.
- $w$ = current weight capacity from $0$ to $35\text{ kg}$.
- $DP[i][w]$ = the maximum priority value achievable.

#### The Recurrence Formula:
$$DP[i][w] = \begin{cases} 
DP[i-1][w] & \text{if } w_i > w \quad (\text{parcel is too heavy to fit}) \\ 
\max\Big(DP[i-1][w], \; DP[i-1][w - w_i] + v_i\Big) & \text{if } w_i \le w \quad (\text{max of leaving it vs taking it})
\end{cases}$$

---

### Q7: Show the actual DP table working and the selected parcels.
**Answer:**  

#### Step-by-Step DP State Matrix (First 8 parcels, capacities 0 to 10 kg):
```text
Item (w, v)       | w=0   w=1   w=2   w=3    w=4    w=5    w=6    w=7    w=8    w=9    w=10
--------------------------------------------------------------------------------------------
Base (0, 0)       |   0     0     0     0      0      0      0      0      0      0      0
1. PKG-104 (6k,1350)| 0     0     0     0      0      0   1350   1350   1350   1350   1350
2. PKG-101 (8k,1253)| 0     0     0     0      0      0   1350   1350   1350   1350   1350
3. PKG-109 (3k,1243)| 0     0     0  1243   1243   1243   1350   1350   1350   2593   2593
4. PKG-112 (5k, 685)| 0     0     0  1243   1243   1243   1350   1350   1928   2593   2593
5. PKG-102 (5k, 675)| 0     0     0  1243   1243   1243   1350   1350   1928   2593   2593
6. PKG-106 (7k, 640)| 0     0     0  1243   1243   1243   1350   1350   1928   2593   2593
7. PKG-103 (12k,662)| 0     0     0  1243   1243   1243   1350   1350   1928   2593   2593
8. PKG-105 (4k, 295)| 0     0     0  1243   1243   1243   1350   1538   1928   2593   2593
```

#### How Backtracking Reconstructs the Chosen Items:
We start at cell $DP[12][35]$ and compare it to $DP[11][35]$:
- If $DP[i][w] \neq DP[i-1][w]$, item $i$ **was packed**! We add it to the trip, subtract its weight $w \leftarrow w - w_i$, and move to row $i-1$.
- If $DP[i][w] == DP[i-1][w]$, item $i$ **was left behind** for the next shift. We move directly to row $i-1$.

#### Resulting Packing Plan:
| Selected Parcel | Customer | Destination | Weight | Priority Tier | Value Score |
|:---:|:---|:---|:---:|:---:|:---:|
| `PKG-104` | Medanta Pharmacy | `MEDANTA_MEDICITY` | 6 kg | CRITICAL | 1350.00 |
| `PKG-101` | Dr. Ramesh Verma | `KRMU_CAMPUS` | 8 kg | CRITICAL | 1253.33 |
| `PKG-109` | Sneha Roy | `IFFCO_CHOWK` | 3 kg | CRITICAL | 1243.33 |
| `PKG-112` | KRMU Admissions | `KRMU_CAMPUS` | 5 kg | HIGH | 685.00 |
| `PKG-102` | Aarav Sharma | `CYBER_HUB` | 5 kg | HIGH | 675.00 |
| `PKG-106` | Pooja Gupta | `UDYOG_VIHAR` | 7 kg | HIGH | 640.00 |

- **Total Packed Weight**: $6 + 8 + 3 + 5 + 5 + 7 = \mathbf{34\text{ kg}}$ (out of 35 kg capacity)
- **Vehicle Utilization**: **$97.14\%$** (only 1 kg empty space remaining!)
- **Total Utility Delivered**: **$5846.66\text{ points}$**

---

### Q8: Why can't we use a Greedy approach (Value-to-Weight ratio) instead of DP?
**Answer:**  
In **Fractional Knapsack**, items can be cut (e.g., liquids, grains). Greedy works there in $O(N \log N)$.  
In **0/1 Knapsack**, courier boxes are **indivisible**. You cannot cut a laptop or medicine box in half.

#### Simple Proof / Counter-Example:
Suppose our vehicle has a capacity of **$W = 50\text{ kg}$**, and we have three parcels:
- Parcel 1: Weight = 10 kg, Value = ₹60 $\rightarrow$ Ratio = **6.0**
- Parcel 2: Weight = 20 kg, Value = ₹100 $\rightarrow$ Ratio = **5.0**
- Parcel 3: Weight = 30 kg, Value = ₹120 $\rightarrow$ Ratio = **4.0**

- **Greedy Choice**:
  1. Picks Parcel 1 (highest ratio 6.0): Uses 10 kg, leaves 40 kg. Value = ₹60.
  2. Picks Parcel 2 (next ratio 5.0): Uses 20 kg, leaves 20 kg. Total Value = ₹160.
  3. Parcel 3 needs 30 kg, but only 20 kg is left. Cannot fit!
  - **Greedy Total Value = ₹160**.

- **Dynamic Programming Choice**:
  - DP evaluates all sub-combinations and packs **Parcel 2 (20 kg)** + **Parcel 3 (30 kg)** = exactly 50 kg!
  - **DP Total Value = ₹100 + ₹120 = ₹220**.

**Conclusion**: The Greedy approach achieves only ₹160, whereas DP achieves the true optimal ₹220 ($37.5\%$ better). Therefore, DP is mandatory for real-world courier packing.

---

# SECTION 3: GRAPH PROCESSING & ROUTE OPTIMIZATION (PHASE 3 WORKING)

### Q9: How is the road network represented in Python?
**Answer:**  
The road network is represented using an **Adjacency List** (`dict` of lists).  
Road networks in cities are sparse: most intersections connect to only 2, 3, or 4 other roads. An Adjacency Matrix would waste $O(V^2)$ memory storing zeros. The Adjacency List takes only $O(V + E)$ space.

```python
self.adj = {
    "DEPOT_SECTOR_18": [("UDYOG_VIHAR", 3.2 km), ("IFFCO_CHOWK", 4.5 km)],
    "UDYOG_VIHAR":    [("DEPOT_SECTOR_18", 3.2 km), ("CYBER_HUB", 2.8 km)],
    "CYBER_HUB":      [("UDYOG_VIHAR", 2.8 km), ("GOLF_COURSE_ROAD", 5.8 km), ("IFFCO_CHOWK", 4.0 km)],
    ...
}
```

---

### Q10: How does Dijkstra's algorithm find the shortest paths? Show a manual trace.
**Answer:**  
Dijkstra’s Algorithm finds the shortest path from a starting node to all other nodes using a **Min-Heap (Priority Queue)**.

#### Manual Trace Example:
Find the shortest path from `DEPOT_SECTOR_18` to `CYBER_HUB`:
1. Start at `DEPOT`. Set `dist[DEPOT] = 0`, all others = $\infty$. Push `(0, DEPOT)` to Min-Heap.
2. Pop `DEPOT`. Inspect neighbors:
   - `UDYOG_VIHAR`: $0 + 3.2 = 3.2\text{ km}$. Update `dist[UDYOG_VIHAR] = 3.2`, predecessor = `DEPOT`.
   - `IFFCO_CHOWK`: $0 + 4.5 = 4.5\text{ km}$. Update `dist[IFFCO_CHOWK] = 4.5`, predecessor = `DEPOT`.
3. Pop closest node: `UDYOG_VIHAR` (distance 3.2 km). Inspect its neighbor:
   - `CYBER_HUB`: $3.2 + 2.8 = 6.0\text{ km}$. Update `dist[CYBER_HUB] = 6.0`, predecessor = `UDYOG_VIHAR`.
4. Pop `IFFCO_CHOWK` (distance 4.5 km). Its path to `CYBER_HUB` would be $4.5 + 4.0 = 8.5\text{ km}$ (longer than 6.0 km, so ignored).
5. **Shortest Path to `CYBER_HUB`**: `DEPOT_SECTOR_18` $\rightarrow$ `UDYOG_VIHAR` $\rightarrow$ `CYBER_HUB` (**Total: 6.0 km**).

---

### Q11: How is the delivery route determined using the TSP approach?
**Answer:**  
From the 6 selected parcels, we have **5 unique customer stops** to visit:
1. `UDYOG_VIHAR`
2. `CYBER_HUB`
3. `IFFCO_CHOWK`
4. `MEDANTA_MEDICITY`
5. `KRMU_CAMPUS`
plus the starting/ending point: `DEPOT_SECTOR_18`.

Finding the optimal visiting sequence is the **Traveling Salesperson Problem (TSP)**, which is NP-hard. We use a two-step approximation:
1. **Nearest Neighbor (Greedy)**: Start at the Depot, always drive to the nearest unvisited stop next, and once all stops are done, return to the Depot.
2. **2-Opt Local Search**: Takes the route and checks if uncrossing any two road connections shortens the total loop. It continues swapping until no further shortcut exists.

---

### Q12: Show the final delivery route working and turn-by-turn road legs.
**Answer:**  
Here is the exact route generated by the program:

```
[DEPOT] ──(3.2 km)──> [UDYOG_VIHAR] ──(2.8 km)──> [CYBER_HUB]
                                                        │
                                                     (4.0 km)
                                                        │
                                                        ▼
[DEPOT] <──(29.5 km)── [KRMU_CAMPUS] <──(18.5 km)── [MEDANTA] <──(7.5 km)── [IFFCO_CHOWK]
```

#### Detailed Leg-by-Leg Turn-by-Turn Manifest:
| Leg | From | To | Distance | Duration | Actual Road Junctions Driven |
|:---:|:---|:---|:---:|:---:|:---|
| **1** | `DEPOT_SECTOR_18` | `UDYOG_VIHAR` | 3.20 km | ~11.4 mins | `DEPOT` $\rightarrow$ `UDYOG_VIHAR` |
| **2** | `UDYOG_VIHAR` | `CYBER_HUB` | 2.80 km | ~10.6 mins | `UDYOG_VIHAR` $\rightarrow$ `CYBER_HUB` |
| **3** | `CYBER_HUB` | `IFFCO_CHOWK` | 4.00 km | ~13.0 mins | `CYBER_HUB` $\rightarrow$ `IFFCO_CHOWK` |
| **4** | `IFFCO_CHOWK` | `MEDANTA_MEDICITY` | 7.50 km | ~20.0 mins | `IFFCO_CHOWK` $\rightarrow$ `RAJIV_CHOWK` $\rightarrow$ `MEDANTA` |
| **5** | `MEDANTA_MEDICITY` | `KRMU_CAMPUS` | 18.50 km | ~42.0 mins | `MEDANTA` $\rightarrow$ `SOHNA_ROAD` $\rightarrow$ `KRMU_CAMPUS` |
| **6** | `KRMU_CAMPUS` | `DEPOT_SECTOR_18` | 29.50 km | ~59.0 mins | `KRMU` $\rightarrow$ `SOHNA_ROAD` $\rightarrow$ `RAJIV_CHOWK` $\rightarrow$ `IFFCO` $\rightarrow$ `DEPOT` |

- **Total Round-Trip Distance**: **65.50 km**
- **Estimated Shift Duration**: **156.0 minutes (2.6 hours)** including a 5-minute handover at each customer doorstep.
- **Approximation Quality**: An exact brute-force check of all $5! = 120$ possible routes confirms that **65.50 km is the global minimum (100% optimal)**.

---

# SECTION 4: COMPLEXITY, TESTING & VIVA DEFENSE

### Q13: What are the time and space complexities of every phase?
**Answer:**  

| Phase | Algorithmic Component | Time Complexity | Space Complexity | Why this Complexity? |
|:---|:---|:---:|:---:|:---|
| **Phase 2** | **MergeSort (Prioritization)** | $\Theta(N \log N)$ | $O(N)$ | Divides list in half $\log N$ times; merges $N$ items at each level. |
| **Phase 2** | **0/1 Knapsack DP (Box Filling)** | $O(N \cdot W)$ | $O(N \cdot W)$ | Fills table of size $(N+1) \times (W+1)$. Space-optimized version is $O(W)$. |
| **Phase 3** | **Dijkstra’s Algorithm (Shortest Paths)** | $O((V + E) \log V)$ | $O(V)$ | Every vertex popped from min-heap once; every edge relaxed once. |
| **Phase 3** | **Nearest Neighbor + 2-Opt (TSP Tour)** | $O(k^2)$ | $O(k)$ | Evaluates distance to $k$ unvisited nodes at each step; 2-Opt swaps pairs of edges. |

*Notation: $N$ = number of parcels, $W$ = vehicle capacity, $V$ = road network nodes, $E$ = road network edges, $k$ = delivery stops.*

---

### Q14: How does the system perform when tested on larger datasets?
**Answer:**  
The system was benchmarked across three datasets in `tests/test_courier_planner.py` and `main.py --benchmark`:

| Dataset Size | Number of Parcels | Vehicle Capacity | Total Pipeline Execution Time | Status |
|:---|:---:|:---:|:---:|:---:|
| **Small (Demo)** | 12 parcels | 35 kg | **0.18 ms** | Pass (100% Optimal) |
| **Medium** | 50 parcels | 60 kg | **0.68 ms** | Pass (100% Optimal) |
| **Large (Stress Test)**| 200 parcels | 150 kg | **2.76 ms** | Pass (100% Optimal) |

Even for 200 parcels across a 30-node road network, the entire planning pipeline finishes in under **3 milliseconds**, proving the algorithms are production-ready.

---

### Q15: How can the code be modified during the viva demonstration?
**Answer:**  

1. **If the evaluator asks to prioritize by Parcel Price instead of Delivery Deadline**:
   - In `main.py` or `src/sorting.py`, change the sort key function:
     ```python
     # Sort by item monetary value descending
     sorted_parcels, _ = ParcelSorter.merge_sort(parcels, key=lambda p: -p.item_value)
     ```

2. **If the vehicle capacity is changed (e.g., from 35 kg to 50 kg)**:
   - Run via terminal with `--capacity`:
     ```bash
     python main.py --capacity 50
     ```
   - Or select Option 6 in the interactive menu (`python main.py --interactive`).

3. **If an unseen dataset file is provided by the examiner**:
   - Place the file in the project folder and run:
     ```bash
     python main.py --dataset unseen.json --capacity 40
     ```

4. **If negative weights or zero capacity is passed**:
   - The code includes defensive checks: `if W <= 0: return PackingPlan(selected_parcels=[])`.
   - For road networks, Dijkstra raises an alert if an unreachable node has $\text{dist} = \infty$.

---

### Q16: How do you run the complete project?
**Answer:**  

1. **Launch Live Interactive Web Application (Overview + Simulator)**:
   ```bash
   python main.py --web
   ```
   *(Live Production URL: [https://mini-courier-planner-alpha.vercel.app](https://mini-courier-planner-alpha.vercel.app))*

2. **Run Dynamic Live CLI Simulation**:
   ```bash
   python main.py --random --count 18 --traffic --multi-trip --live --algo QuickSort
   ```

3. **Run All 17 Automated Unit & API Tests**:
   ```bash
   python -m unittest discover tests -v
   ```

4. **Open the Interactive Menu**:
   ```bash
   python main.py --interactive
   ```

5. **Re-generate All Graphical Plots**:
   ```bash
   python main.py --benchmark
   ```
   *(Saves charts to `reports/charts/`: `sorting_comparison.png`, `knapsack_scaling.png`, `routing_performance.png`, `pipeline_breakdown.png`, `route_map_visualization.png`).*

---

# SECTION 4B: INTERACTIVE WEB FRONTEND & SCREENSHOTS

The system ships with a live two-page web interface (`src/static/overview.html` and `src/static/dashboard.html`) backed by `src/web_dashboard.py` and deployed on Vercel (`api/index.py`):

- **Executive Overview & Report (`/`)**: ![Overview Report](screenshots/overview_report.png)
- **Interactive Live Route Dashboard (`/dashboard`)**: ![Live Dashboard](screenshots/dashboard_main.png)
- **0/1 Knapsack DP Backtracking & Greedy Comparison**: ![Knapsack DP Tab](screenshots/dashboard_knapsack_dp.png)
- **Dijkstra APSP Matrix & TSP Optimality Comparison**: ![Dijkstra & TSP Tab](screenshots/dashboard_dijkstra_tsp.png)
- **Live Multi-Scale Empirical Benchmarks**: ![Scaling Benchmarks Tab](screenshots/dashboard_benchmarks.png)

---

# SECTION 5: CONCLUSION & LEARNING OUTCOMES

Through this Capstone Project, all four prescribed Course Outcomes (`CO1`, `CO2`, `CO3`, `CO4`) have been achieved:
1. **CO1 (Algorithm Analysis)**: Analyzed time and space complexities of Divide-and-Conquer, Dynamic Programming, Greedy, and Graph algorithms.
2. **CO2 (Problem Formulation)**: Modeled a practical courier dispatch scenario into well-defined algorithmic abstractions (Sorting, Knapsack, Shortest Path, TSP).
3. **CO3 (Implementation)**: Implemented modular, bug-free Python code without reliance on high-level solver black-boxes.
4. **CO4 (Evaluation & Synthesis - Bloom's L5)**: Evaluated trade-offs between exact and heuristic solutions, empirically validated theoretical complexities, and demonstrated that combining established algorithms solves complex multi-stage engineering challenges.

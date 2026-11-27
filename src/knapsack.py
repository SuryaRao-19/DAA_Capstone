"""
knapsack.py - 0/1 Knapsack Dynamic Programming for Vehicle Box Filling
Implements optimal parcel selection under vehicle payload constraint,
reconstructing the chosen items, providing DP table visualization,
and comparing against Greedy Fractional Knapsack.
"""

import time
from typing import List, Tuple, Dict, Any
from src.models import Parcel, PackingPlan


class KnapsackOptimizer:
    """
    Optimizes parcel packing into a vehicle using Dynamic Programming (0/1 Knapsack).
    Weight constraint = vehicle payload capacity.
    Value = parcel utility/composite priority score.
    """

    @classmethod
    def solve_01_knapsack(
        cls,
        parcels: List[Parcel],
        capacity: int,
        use_priority_as_value: bool = True
    ) -> PackingPlan:
        """
        Solves the 0/1 Knapsack problem using a 2D Dynamic Programming table.
        Reconstructs the exact selected parcel subset via backtracking.
        
        Recurrence:
            DP[i][w] = DP[i-1][w]                           if weight[i-1] > w
            DP[i][w] = max(DP[i-1][w], 
                           DP[i-1][w - weight[i-1]] + val)  otherwise
        
        Time Complexity: O(N * W) where N = len(parcels), W = capacity
        Space Complexity: O(N * W) for table
        """
        t0 = time.perf_counter()
        n = len(parcels)
        W = int(capacity)

        if n == 0 or W <= 0:
            return PackingPlan(
                selected_parcels=[],
                unselected_parcels=list(parcels),
                total_weight=0,
                max_capacity=W,
                total_value_score=0.0,
                utilization_percentage=0.0,
                execution_time_ms=0.0
            )

        # Values and weights arrays (1-indexed for DP table simplicity)
        weights = [p.weight for p in parcels]
        # Use integer-scaled values for accurate DP indexing
        if use_priority_as_value:
            values = [int(round(p.composite_score)) for p in parcels]
        else:
            values = [p.item_value for p in parcels]

        # Initialize DP table of size (N + 1) x (W + 1) with zeros
        dp = [[0] * (W + 1) for _ in range(n + 1)]

        # Fill DP table
        for i in range(1, n + 1):
            w_curr = weights[i - 1]
            v_curr = values[i - 1]
            for w in range(W + 1):
                if w_curr > w:
                    dp[i][w] = dp[i - 1][w]
                else:
                    dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - w_curr] + v_curr)

        # Backtrack to find chosen items
        selected_indices = []
        curr_w = W
        for i in range(n, 0, -1):
            # If current cell value differs from previous row, item i-1 was included
            if dp[i][curr_w] != dp[i - 1][curr_w]:
                selected_indices.append(i - 1)
                curr_w -= weights[i - 1]

        selected_indices.reverse()
        selected_set = set(selected_indices)

        selected_parcels = [parcels[i] for i in selected_indices]
        unselected_parcels = [parcels[i] for i in range(n) if i not in selected_set]

        total_weight = sum(p.weight for p in selected_parcels)
        total_val = sum(p.composite_score for p in selected_parcels)
        utilization = (total_weight / W * 100.0) if W > 0 else 0.0
        elapsed_ms = (time.perf_counter() - t0) * 1000

        # Extract a small snippet of the DP table for report / verification evidence
        table_snippet = [row[:min(W + 1, 15)] for row in dp[:min(n + 1, 10)]]

        return PackingPlan(
            selected_parcels=selected_parcels,
            unselected_parcels=unselected_parcels,
            total_weight=total_weight,
            max_capacity=W,
            total_value_score=round(total_val, 2),
            utilization_percentage=round(utilization, 2),
            dp_table_snippet=table_snippet,
            execution_time_ms=round(elapsed_ms, 4)
        )

    @classmethod
    def solve_01_knapsack_space_optimized(
        cls,
        parcels: List[Parcel],
        capacity: int
    ) -> Tuple[int, float]:
        """
        Solves 0/1 Knapsack using a 1D array of size (W + 1).
        Iterates weights backwards to ensure 0/1 item reuse semantics.
        Time Complexity: O(N * W)
        Space Complexity: O(W)
        Returns: (max_value, execution_time_ms)
        """
        t0 = time.perf_counter()
        W = int(capacity)
        dp = [0] * (W + 1)

        for p in parcels:
            w_curr = p.weight
            v_curr = int(round(p.composite_score))
            for w in range(W, w_curr - 1, -1):
                dp[w] = max(dp[w], dp[w - w_curr] + v_curr)

        elapsed_ms = (time.perf_counter() - t0) * 1000
        return dp[W], round(elapsed_ms, 4)

    @classmethod
    def greedy_fractional_knapsack(
        cls,
        parcels: List[Parcel],
        capacity: int
    ) -> Dict[str, Any]:
        """
        Greedy Fractional Knapsack (for educational comparison and Viva Voce).
        Sorts items by value/weight ratio descending.
        Takes fractions of items when capacity is limited.
        Shows why greedy fails for discrete 0/1 parcels!
        """
        W = float(capacity)
        items_with_ratio = []
        for p in parcels:
            ratio = (p.composite_score / p.weight) if p.weight > 0 else 0
            items_with_ratio.append((p, ratio))

        # Sort descending by ratio
        items_with_ratio.sort(key=lambda x: x[1], reverse=True)

        total_value = 0.0
        current_weight = 0.0
        allocations = []

        for p, ratio in items_with_ratio:
            if current_weight + p.weight <= W:
                current_weight += p.weight
                total_value += p.composite_score
                allocations.append((p.parcel_id, 1.0, p.weight, p.composite_score))
            else:
                remaining_w = W - current_weight
                if remaining_w > 0:
                    fraction = remaining_w / p.weight
                    current_weight += remaining_w
                    total_value += p.composite_score * fraction
                    allocations.append((p.parcel_id, round(fraction, 2), remaining_w, round(p.composite_score * fraction, 2)))
                break

        return {
            "total_value": round(total_value, 2),
            "total_weight": round(current_weight, 2),
            "capacity": capacity,
            "allocations": allocations
        }

    @classmethod
    def format_dp_table_string(
        cls,
        parcels: List[Parcel],
        capacity: int,
        max_rows: int = 8,
        max_cols: int = 12
    ) -> str:
        """
        Generates a clean ASCII table representation of the DP table for demonstration evidence.
        """
        plan = cls.solve_01_knapsack(parcels, capacity)
        n = min(len(parcels), max_rows)
        W = min(capacity, max_cols)

        weights = [p.weight for p in parcels[:n]]
        values = [int(round(p.composite_score)) for p in parcels[:n]]

        dp = [[0] * (W + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            w_curr = weights[i - 1]
            v_curr = values[i - 1]
            for w in range(W + 1):
                if w_curr > w:
                    dp[i][w] = dp[i - 1][w]
                else:
                    dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - w_curr] + v_curr)

        # Header
        col_width = 7
        header = "Item (w, v)  | " + "".join(f"w={w}".center(col_width) for w in range(W + 1))
        separator = "-" * len(header)
        lines = [header, separator]

        # Row 0
        r0 = "Base (0, 0)  | " + "".join(str(dp[0][w]).center(col_width) for w in range(W + 1))
        lines.append(r0)

        for i in range(1, n + 1):
            p = parcels[i - 1]
            label = f"{p.parcel_id[:6]}({p.weight}k,{values[i-1]})".ljust(13)
            row_vals = "".join(str(dp[i][w]).center(col_width) for w in range(W + 1))
            lines.append(f"{label}| {row_vals}")

        return "\n".join(lines)

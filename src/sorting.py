"""
sorting.py - Sorting and Prioritization Algorithms for Parcels
Implements MergeSort, QuickSort, and HeapSort with instrumentation for operations
and comparative performance benchmarking.
"""

import time
from typing import List, Callable, Any, Tuple
from src.models import Parcel


class ParcelSorter:
    """
    Provides multiple sorting algorithms to prioritize parcels by deadline or priority score.
    Includes operation tracking (comparisons, swaps/assignments) for complexity analysis.
    """

    @staticmethod
    def default_deadline_key(p: Parcel) -> Tuple[float, float]:
        """
        Primary sort key: earliest deadline first (ascending),
        Secondary tie-breaker: highest composite score first (descending).
        """
        return (p.deadline_hours, -p.composite_score)

    @staticmethod
    def priority_score_key(p: Parcel) -> float:
        """
        Highest priority score first (descending).
        """
        return -p.composite_score

    # --------------------------------------------------------------------------
    # 1. MergeSort (Stable, Divide-and-Conquer, O(N log N) worst/avg/best)
    # --------------------------------------------------------------------------
    @classmethod
    def merge_sort(
        cls,
        parcels: List[Parcel],
        key: Callable[[Parcel], Any] = None
    ) -> Tuple[List[Parcel], int]:
        """
        Executes stable MergeSort on the list of parcels.
        Returns: (sorted_list, comparison_count)
        Time Complexity: O(N log N)
        Space Complexity: O(N)
        """
        if key is None:
            key = cls.default_deadline_key

        comparisons = [0]

        def _merge(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
            result = []
            i = j = 0
            while i < len(left) and j < len(right):
                comparisons[0] += 1
                if key(left[i]) <= key(right[j]):
                    result.append(left[i])
                    i += 1
                else:
                    result.append(right[j])
                    j += 1
            result.extend(left[i:])
            result.extend(right[j:])
            return result

        def _divide_and_conquer(arr: List[Parcel]) -> List[Parcel]:
            if len(arr) <= 1:
                return arr
            mid = len(arr) // 2
            left_half = _divide_and_conquer(arr[:mid])
            right_half = _divide_and_conquer(arr[mid:])
            return _merge(left_half, right_half)

        sorted_list = _divide_and_conquer(list(parcels))
        return sorted_list, comparisons[0]

    # --------------------------------------------------------------------------
    # 2. QuickSort (In-place Partitioning, O(N log N) avg, O(N^2) worst-case)
    # --------------------------------------------------------------------------
    @classmethod
    def quick_sort(
        cls,
        parcels: List[Parcel],
        key: Callable[[Parcel], Any] = None
    ) -> Tuple[List[Parcel], int]:
        """
        Executes QuickSort using Median-of-Three pivot selection to avoid worst-case O(N^2).
        Returns: (sorted_list, comparison_count)
        Time Complexity: O(N log N) average, O(N^2) worst case
        Space Complexity: O(log N) recursive call stack
        """
        if key is None:
            key = cls.default_deadline_key

        arr = list(parcels)
        comparisons = [0]

        def _median_of_three(low: int, high: int) -> int:
            mid = (low + high) // 2
            # Sort low, mid, high to find median
            if key(arr[low]) > key(arr[mid]):
                arr[low], arr[mid] = arr[mid], arr[low]
            if key(arr[low]) > key(arr[high]):
                arr[low], arr[high] = arr[high], arr[low]
            if key(arr[mid]) > key(arr[high]):
                arr[mid], arr[high] = arr[high], arr[mid]
            # Median is now at mid; swap with high - 1 for pivot
            return mid

        def _partition(low: int, high: int) -> int:
            if high - low >= 3:
                mid_idx = _median_of_three(low, high)
                arr[mid_idx], arr[high] = arr[high], arr[mid_idx]

            pivot = arr[high]
            pivot_key = key(pivot)
            i = low - 1

            for j in range(low, high):
                comparisons[0] += 1
                if key(arr[j]) <= pivot_key:
                    i += 1
                    arr[i], arr[j] = arr[j], arr[i]

            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            return i + 1

        def _qsort(low: int, high: int):
            if low < high:
                pi = _partition(low, high)
                _qsort(low, pi - 1)
                _qsort(pi + 1, high)

        if len(arr) > 1:
            _qsort(0, len(arr) - 1)

        return arr, comparisons[0]

    # --------------------------------------------------------------------------
    # 3. HeapSort (Binary Max-Heap, O(N log N) worst/avg, In-place O(1) space)
    # --------------------------------------------------------------------------
    @classmethod
    def heap_sort(
        cls,
        parcels: List[Parcel],
        key: Callable[[Parcel], Any] = None
    ) -> Tuple[List[Parcel], int]:
        """
        Executes HeapSort on the list of parcels.
        Returns: (sorted_list, comparison_count)
        Time Complexity: O(N log N)
        Space Complexity: O(1) auxiliary
        """
        if key is None:
            key = cls.default_deadline_key

        arr = list(parcels)
        n = len(arr)
        comparisons = [0]

        def _heapify(size: int, root_idx: int):
            largest = root_idx
            left = 2 * root_idx + 1
            right = 2 * root_idx + 2

            if left < size:
                comparisons[0] += 1
                if key(arr[left]) > key(arr[largest]):
                    largest = left

            if right < size:
                comparisons[0] += 1
                if key(arr[right]) > key(arr[largest]):
                    largest = right

            if largest != root_idx:
                arr[root_idx], arr[largest] = arr[largest], arr[root_idx]
                _heapify(size, largest)

        # Build max-heap (bottom-up)
        for i in range(n // 2 - 1, -1, -1):
            _heapify(n, i)

        # Extract elements one by one from heap
        for i in range(n - 1, 0, -1):
            arr[i], arr[0] = arr[0], arr[i]
            _heapify(i, 0)

        return arr, comparisons[0]

    # --------------------------------------------------------------------------
    # Benchmark and Comparison Helper
    # --------------------------------------------------------------------------
    @classmethod
    def benchmark_sorting(
        cls,
        parcels: List[Parcel]
    ) -> dict:
        """
        Runs and compares all sorting implementations on the same input parcel list.
        """
        results = {}

        # MergeSort
        t0 = time.perf_counter()
        ms_res, ms_cmp = cls.merge_sort(parcels)
        t_ms = (time.perf_counter() - t0) * 1000

        # QuickSort
        t0 = time.perf_counter()
        qs_res, qs_cmp = cls.quick_sort(parcels)
        t_qs = (time.perf_counter() - t0) * 1000

        # HeapSort
        t0 = time.perf_counter()
        hs_res, hs_cmp = cls.heap_sort(parcels)
        t_hs = (time.perf_counter() - t0) * 1000

        # Builtin TimSort
        t0 = time.perf_counter()
        ts_res = sorted(parcels, key=cls.default_deadline_key)
        t_ts = (time.perf_counter() - t0) * 1000

        results["MergeSort"] = {
            "time_ms": round(t_ms, 4),
            "comparisons": ms_cmp,
            "stable": True,
            "sorted_parcels": [p.parcel_id for p in ms_res]
        }
        results["QuickSort"] = {
            "time_ms": round(t_qs, 4),
            "comparisons": qs_cmp,
            "stable": False,
            "sorted_parcels": [p.parcel_id for p in qs_res]
        }
        results["HeapSort"] = {
            "time_ms": round(t_hs, 4),
            "comparisons": hs_cmp,
            "stable": False,
            "sorted_parcels": [p.parcel_id for p in hs_res]
        }
        results["TimSort (Python Builtin)"] = {
            "time_ms": round(t_ts, 4),
            "comparisons": "N/A",
            "stable": True,
            "sorted_parcels": [p.parcel_id for p in ts_res]
        }

        return results

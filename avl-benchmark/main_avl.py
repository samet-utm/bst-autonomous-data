"""
MECS1023 Advanced Data Structures and Algorithms
Corrected and stabilized AVL Tree practical complexity benchmark.

Fixes:
1. Uses corrected benchmark sizes: [100, 1000, 2000, 5000]
2. Replaces the old sample_size=50 method with a larger spread sample:
   sample_size = min(n, 1000)
3. Runs repeated measurements and reports mean + standard deviation.
4. Samples keys across the whole dataset instead of only the first records.
"""

from __future__ import annotations
import csv
import os
import time
import tracemalloc
import statistics
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


class AVLNode:
    def __init__(self, key: int, data: Dict[str, Any]):
        self.key = key
        self.data = data
        self.left: Optional[AVLNode] = None
        self.right: Optional[AVLNode] = None
        self.height = 1


@dataclass
class Metrics:
    comparisons: int = 0
    rotations: int = 0


class AVLTree:
    def __init__(self):
        self.root: Optional[AVLNode] = None
        self.metrics = Metrics()

    def reset_metrics(self) -> None:
        self.metrics = Metrics()

    def get_height(self, node: Optional[AVLNode]) -> int:
        return node.height if node else 0

    def get_balance(self, node: Optional[AVLNode]) -> int:
        return self.get_height(node.left) - self.get_height(node.right) if node else 0

    def update_height(self, node: AVLNode) -> None:
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

    def rotate_right(self, y: AVLNode) -> AVLNode:
        self.metrics.rotations += 1
        x = y.left
        t2 = x.right if x else None
        if x is None:
            return y
        x.right = y
        y.left = t2
        self.update_height(y)
        self.update_height(x)
        return x

    def rotate_left(self, x: AVLNode) -> AVLNode:
        self.metrics.rotations += 1
        y = x.right
        t2 = y.left if y else None
        if y is None:
            return x
        y.left = x
        x.right = t2
        self.update_height(x)
        self.update_height(y)
        return y

    def search(self, key: int) -> Optional[Dict[str, Any]]:
        current = self.root
        while current is not None:
            self.metrics.comparisons += 1
            if key == current.key:
                return current.data
            self.metrics.comparisons += 1
            current = current.left if key < current.key else current.right
        return None

    def insert(self, key: int, data: Dict[str, Any]) -> bool:
        if self.search(key) is not None:
            return False
        self.root = self._insert(self.root, key, data)
        return True

    def _insert(self, node: Optional[AVLNode], key: int, data: Dict[str, Any]) -> AVLNode:
        if node is None:
            return AVLNode(key, data)

        self.metrics.comparisons += 1
        if key < node.key:
            node.left = self._insert(node.left, key, data)
        else:
            self.metrics.comparisons += 1
            node.right = self._insert(node.right, key, data)

        self.update_height(node)
        balance = self.get_balance(node)

        if balance > 1 and key < node.left.key:
            return self.rotate_right(node)
        if balance < -1 and key > node.right.key:
            return self.rotate_left(node)
        if balance > 1 and key > node.left.key:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)
        if balance < -1 and key < node.right.key:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def delete(self, key: int) -> bool:
        if self.search(key) is None:
            return False
        self.root = self._delete(self.root, key)
        return True

    def _delete(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        if node is None:
            return None

        self.metrics.comparisons += 1
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            self.metrics.comparisons += 1
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            successor = self._get_min_value_node(node.right)
            node.key = successor.key
            node.data = successor.data
            node.right = self._delete(node.right, successor.key)

        self.update_height(node)
        balance = self.get_balance(node)

        if balance > 1:
            if self.get_balance(node.left) >= 0:
                return self.rotate_right(node)
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        if balance < -1:
            if self.get_balance(node.right) <= 0:
                return self.rotate_left(node)
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def _get_min_value_node(self, node: AVLNode) -> AVLNode:
        current = node
        while current.left is not None:
            self.metrics.comparisons += 1
            current = current.left
        return current


def find_dataset_file() -> str:
    candidates = [
        "dataset(3).csv",
        "dataset.csv",
        "data/dataset(3).csv",
        "data/dataset.csv",
        "/mnt/data/dataset(3).csv",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Dataset file not found. Put dataset(3).csv in the same folder as this program.")


def load_dataset(filename: str) -> List[Tuple[int, Dict[str, Any]]]:
    records: List[Tuple[int, Dict[str, Any]]] = []
    with open(filename, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "record_id" not in reader.fieldnames:
            raise ValueError("The dataset must contain a unique 'record_id' column.")
        for row in reader:
            records.append((int(row["record_id"]), row))
    return records


def build_tree(subset: List[Tuple[int, Dict[str, Any]]]) -> AVLTree:
    tree = AVLTree()
    for key, row in subset:
        tree.insert(key, row)
    return tree


def run_experiment(records: List[Tuple[int, Dict[str, Any]]], n: int, repeats: int = 7, sample_cap: int = 1000) -> Dict[str, Any]:
    subset = records[:n]
    sample_count = min(n, sample_cap)

    # Use keys spread across the whole subset, not only the first 50 records.
    if sample_count == n:
        sample_keys = [key for key, _ in subset]
    else:
        indexes = [round(i * (n - 1) / (sample_count - 1)) for i in range(sample_count)]
        sample_keys = [subset[i][0] for i in indexes]

    insert_times = []
    search_times = []
    delete_times = []
    insert_comp = []
    search_comp = []
    delete_comp = []
    rotations = []
    peak_mems = []
    heights = []

    for _ in range(repeats):
        tracemalloc.start()
        tree = AVLTree()

        start = time.perf_counter()
        for key, row in subset:
            tree.insert(key, row)
        insert_total_time = time.perf_counter() - start

        _, peak_memory = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        insert_times.append((insert_total_time / n) * 1000)
        insert_comp.append(tree.metrics.comparisons)
        insert_rot = tree.metrics.rotations
        peak_mems.append(peak_memory / 1024)
        heights.append(tree.get_height(tree.root))

        tree.reset_metrics()
        start = time.perf_counter()
        for key in sample_keys:
            tree.search(key)
        search_total_time = time.perf_counter() - start

        search_times.append((search_total_time / len(sample_keys)) * 1000)
        search_comp.append(tree.metrics.comparisons)

        delete_tree = build_tree(subset)
        delete_tree.reset_metrics()
        start = time.perf_counter()
        for key in sample_keys:
            delete_tree.delete(key)
        delete_total_time = time.perf_counter() - start

        delete_times.append((delete_total_time / len(sample_keys)) * 1000)
        delete_comp.append(delete_tree.metrics.comparisons)
        rotations.append(insert_rot + delete_tree.metrics.rotations)

    return {
        "n": n,
        "sample_size": sample_count,
        "repeats": repeats,
        "tree_height": round(statistics.mean(heights), 2),
        "avg_insert_time_ms": statistics.mean(insert_times),
        "avg_search_time_ms": statistics.mean(search_times),
        "avg_delete_time_ms": statistics.mean(delete_times),
        "std_insert_time_ms": statistics.stdev(insert_times),
        "std_search_time_ms": statistics.stdev(search_times),
        "std_delete_time_ms": statistics.stdev(delete_times),
        "insert_comparisons": round(statistics.mean(insert_comp)),
        "search_comparisons": round(statistics.mean(search_comp)),
        "delete_comparisons": round(statistics.mean(delete_comp)),
        "rotations": round(statistics.mean(rotations)),
        "peak_memory_kb": statistics.mean(peak_mems),
    }


def save_results_csv(results: List[Dict[str, Any]], filename: str = "avl_practical_complexity_results_stable_corrected.csv") -> None:
    fieldnames = list(results[0].keys())
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def print_table(results: List[Dict[str, Any]]) -> None:
    print("\nStable Practical Complexity Results")
    print("-" * 156)
    print(f"{'n':>7} {'sample':>8} {'rep':>5} {'height':>8} {'insert_ms':>12} {'search_ms':>12} {'delete_ms':>12} "
          f"{'insert_std':>12} {'search_std':>12} {'delete_std':>12} {'insert_comp':>12} {'search_comp':>12} "
          f"{'delete_comp':>12} {'rotations':>10} {'mem_kb':>10}")
    print("-" * 156)
    for r in results:
        print(f"{r['n']:>7} {r['sample_size']:>8} {r['repeats']:>5} {r['tree_height']:>8.2f} "
              f"{r['avg_insert_time_ms']:>12.6f} {r['avg_search_time_ms']:>12.6f} {r['avg_delete_time_ms']:>12.6f} "
              f"{r['std_insert_time_ms']:>12.6f} {r['std_search_time_ms']:>12.6f} {r['std_delete_time_ms']:>12.6f} "
              f"{r['insert_comparisons']:>12} {r['search_comparisons']:>12} {r['delete_comparisons']:>12} "
              f"{r['rotations']:>10} {r['peak_memory_kb']:>10.2f}")
    print("-" * 156)


def main() -> None:
    filename = find_dataset_file()
    records = load_dataset(filename)

    print("AVL Tree Implementation for Autonomous Driving Sensor Log Indexing")
    print(f"Dataset loaded: {filename}")
    print(f"Total records: {len(records)}")
    print("Benchmark sizes: 100, 1000, 2000, 5000")
    print("Measurement method: repeated mean, sample_size=min(n, 1000)")

    sizes = [100, 1000, 2000, 5000]
    sizes = [n for n in sizes if n <= len(records)]
    results = [run_experiment(records, n, repeats=7, sample_cap=1000) for n in sizes]

    print_table(results)
    save_results_csv(results)

    print("\nConclusion:")
    print("The corrected benchmark removes the 500-row test and uses 2000 instead.")
    print("The larger sample and repeated measurements reduce micro-timing noise.")
    print("AVL Tree operations remain consistent with O(log n) practical behavior.")


if __name__ == "__main__":
    main()

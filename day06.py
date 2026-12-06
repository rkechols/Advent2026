import re
from collections import defaultdict

from utils import load_input

DAY = 6
# DAY = 99


def _get_nodes_at_fixed_distance(graph: dict[int, set[int]], node_start: int, *, distance: int) -> set[int]:
    current_set = {node_start}
    visited = current_set.copy()
    for _ in range(distance):
        current_set = {
            neighbor
            for current in current_set
            for neighbor in graph[current]
            if neighbor not in visited
        }  # fmt: skip
        visited.update(current_set)
    return current_set


def main():
    input_str = load_input(DAY).strip()
    graph: dict[int, set[int]] = defaultdict(set)
    for line in input_str.splitlines():
        first, *others = map(int, re.split(r"[-,]", line))
        for other in others:
            graph[first].add(other)
            graph[other].add(first)

    corners = set[int]()
    edges = set[int]()
    centers = set[int]()
    for node, neighbors in graph.items():
        n_neighbors = len(neighbors)
        if n_neighbors == 2:
            corners.add(node)
        elif n_neighbors == 3:
            edges.add(node)
        elif n_neighbors == 4:
            centers.add(node)
        else:
            raise RuntimeError(f"Unexpected number of neighbors on node {node}")
    print(f"{len(corners) = }")
    print(f"{len(edges) / 4 = }")
    print(f"{len(centers) ** 0.5 = }")

    # The grid is a square, and distances are manhattan distance
    # The number of steps from one corner to an adjacent corner (side length) is also the distance to the very center
    # All 4 corners will be exactly this many steps away from one common node, which must be the center
    n_steps = (len(edges) // 4) + 1

    center_candidates = centers
    for corner in list(corners)[:3]:  # 3 corners are sufficient to *triangulate* the center
        center_candidates &= _get_nodes_at_fixed_distance(graph, corner, distance=n_steps)
    if (n := len(center_candidates)) != 1:
        raise RuntimeError(f"Failed to narrow down the center candidates to exactly 1 ({n=})")
    center = next(iter(center_candidates))
    print(f"{center = }")


if __name__ == "__main__":
    main()

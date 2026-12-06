import dataclasses
import re
from collections import defaultdict

import numpy as np

from utils import load_input

DAY = 6


@dataclasses.dataclass
class KnownCoordinate:
    light_id: int
    coord: tuple[int, int]


KNOWN_COORDINATES = [
    KnownCoordinate(light_id=1, coord=(47, 30)),
    KnownCoordinate(light_id=2, coord=(29, 59)),
    KnownCoordinate(light_id=3, coord=(56, 35)),
]

TARGET_LIGHT = 2026


def _find_light_loc(grid: np.ndarray, target_light: int) -> tuple[int, int]:
    for i, row in enumerate(grid):
        for j, light in enumerate(row):
            if light == target_light:
                return i, j
    raise RuntimeError(f"Never found location of light {target_light}")


def _find_target_if_anchors_aligned(grid: np.ndarray) -> tuple[int, int] | None:
    anchor1 = KNOWN_COORDINATES[0]
    anchor1_loc = _find_light_loc(grid, anchor1.light_id)
    translation = np.array(anchor1.coord) - np.array(anchor1_loc)

    for other_anchor in KNOWN_COORDINATES[1:]:
        other_anchor_loc = _find_light_loc(grid, other_anchor.light_id)
        other_anchor_ends_up_at = tuple(map(int, np.array(other_anchor_loc) + translation))
        if other_anchor_ends_up_at != other_anchor.coord:
            return None
    # Anchors are all aligned
    target_loc = _find_light_loc(grid, TARGET_LIGHT)
    target_row, target_col = map(int, np.array(target_loc) + translation)
    return target_row, target_col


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

    if (len(edges) / 4) != (len(centers) ** 0.5):
        raise RuntimeError("Grid isn't square?")

    side_length = (len(edges) // 4) + 2

    grid = np.full((side_length, side_length), None)
    # Arbitrarily pin one corner
    starting_corner = next(iter(corners))
    grid[0, 0] = starting_corner
    # Fill in the first row (arbitrary choice of which of the 2 directions to go)
    used = {starting_corner}
    for j in range(1, side_length - 1):
        next_node = next(iter((graph[grid[0, j - 1]] & edges) - used))
        grid[0, j] = next_node
        used.add(next_node)
    grid[0, -1] = next(iter((graph[grid[0, -2]] & corners) - used))
    # Fill in all the lower rows
    for i in range(1, side_length):
        row_starter = next(iter(graph[grid[i - 1, 0]] - used))
        grid[i, 0] = row_starter
        used.add(row_starter)
        for j in range(1, side_length):
            next_node = next(iter(graph[grid[i, j - 1]] & graph[grid[i - 1, j]] - used))
            grid[i, j] = next_node
            used.add(next_node)

    center_coord = side_length // 2
    center = grid[center_coord, center_coord]
    print(f"{center = }")

    for grid_flip_option in (grid, grid[::-1]):
        for rotation_count in range(4):
            grid_transformed = np.rot90(grid_flip_option, k=rotation_count)
            if target_loc := _find_target_if_anchors_aligned(grid_transformed):
                target_loc_formatted = ",".join(map(str, target_loc))
                print(f"Light {TARGET_LIGHT} is at {target_loc_formatted}")
                return


if __name__ == "__main__":
    main()

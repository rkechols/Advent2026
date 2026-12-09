from enum import StrEnum

import numpy as np

from utils import load_input

DAY = 9
# DAY = 99

DAMAGE = "."

type Location = tuple[int, int]
type Direction = tuple[int, int]

UP: Direction = (-1, 0)
DOWN: Direction = (1, 0)
LEFT: Direction = (0, -1)
RIGHT: Direction = (0, 1)


ALL_DIRECTIONS = {UP, DOWN, LEFT, RIGHT}


def shift(location: Location, direction: Direction) -> Location:
    return location[0] + direction[0], location[1] + direction[1]


class Trace(StrEnum):
    VERTICAL = "|"
    HORIZONTAL = "-"
    DOWN_RIGHT = "F"
    DOWN_LEFT = "7"
    UP_RIGHT = "L"
    UP_LEFT = "J"
    OBSTRUCTION = "#"

    @property
    def directions(self) -> set[Direction]:
        match self:
            case Trace.VERTICAL:
                return {UP, DOWN}
            case Trace.HORIZONTAL:
                return {LEFT, RIGHT}
            case Trace.DOWN_RIGHT:
                return {DOWN, RIGHT}
            case Trace.DOWN_LEFT:
                return {DOWN, LEFT}
            case Trace.UP_RIGHT:
                return {UP, RIGHT}
            case Trace.UP_LEFT:
                return {UP, LEFT}
            case Trace.OBSTRUCTION:
                return set()

    @property
    def cost(self) -> int:
        match self:
            case Trace.VERTICAL:
                return 2
            case Trace.HORIZONTAL:
                return 3
            case Trace.DOWN_RIGHT:
                return 5
            case Trace.DOWN_LEFT:
                return 7
            case Trace.UP_RIGHT:
                return 11
            case Trace.UP_LEFT:
                return 13
            case Trace.OBSTRUCTION:
                raise ValueError("Cannot print obstruction")


def _print_grid(grid: np.ndarray):
    print("\n".join("".join("." if value is None else str(value) for value in row) for row in grid))


def _grid_cost(grid: np.ndarray) -> int:
    sum_cost = 0
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            value: Trace | None = grid[i, j]
            if value is None or value == Trace.OBSTRUCTION:
                continue
            position_factor = 1 + i + (1000 * j)
            tile_cost = value.cost * position_factor
            sum_cost += tile_cost
    return sum_cost


def main():
    input_str = load_input(DAY).strip()
    grid = np.array(
        [
            [
                None if c == DAMAGE else Trace(c)
                for c in line
            ]
            for line in input_str.splitlines()
        ],
        dtype=object,
    )  # fmt: skip
    n_rows, n_cols = grid.shape

    def _in_bounds(location: Location) -> bool:
        return (0 <= location[0] < n_rows) and (0 <= location[1] < n_cols)

    while True:
        found_new_trace = False
        for row in range(n_rows):
            for col in range(n_cols):
                here = row, col
                value: Trace | None = grid[here]
                if value is not None:
                    continue
                neighbor_directions_known = set[Direction]()
                neighbor_directions_maybe = set[Direction]()
                for direction in ALL_DIRECTIONS:
                    neighbor = shift(here, direction)
                    if not _in_bounds(neighbor):
                        continue
                    neighbor_value: Trace | None = grid[neighbor]
                    if neighbor_value is None:
                        neighbor_directions_maybe.add(direction)
                    else:
                        for neighbor_direction in neighbor_value.directions:
                            if shift(neighbor, neighbor_direction) == here:
                                neighbor_directions_known.add(direction)
                                break
                if len(neighbor_directions_known) == 2:
                    this_trace_directions = neighbor_directions_known
                elif len(neighbor_directions_joint := (neighbor_directions_known | neighbor_directions_maybe)) == 2:
                    this_trace_directions = neighbor_directions_joint
                else:
                    this_trace_directions = None
                if this_trace_directions is not None:
                    for trace_candidate in Trace:
                        if trace_candidate.directions == this_trace_directions:
                            grid[here] = trace_candidate
                            found_new_trace = True
                            break
        if not found_new_trace:  # Stop when a full grid pass doesn't resolve any new traces
            break

    _print_grid(grid)
    answer1 = _grid_cost(grid)
    print(f"{answer1 = }")


if __name__ == "__main__":
    main()

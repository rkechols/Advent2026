from enum import StrEnum
from typing import override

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


def _shift(location: Location, direction: Direction) -> Location:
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

    @classmethod
    def with_directions(cls, directions: set[Direction]) -> Trace:
        for trace in Trace:
            if trace.directions == directions:
                return trace
        raise ValueError(f"No trace has the given directions: {directions}")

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


class CircuitState(StrEnum):
    FULL_COVERAGE = "FULL_COVERAGE"
    NON_COVERING = "NON_COVERING"
    NO_CIRCUITS = "NO_CIRCUITS"


class Grid:
    def __init__(self, grid: str):
        super().__init__()
        self._grid = np.array(
            [
                [
                    None if c == DAMAGE else Trace(c)
                    for c in line
                ]
                for line in grid.splitlines()
            ],
            dtype=object,
        )  # fmt: skip

    @property
    def n_rows(self) -> int:
        return self._grid.shape[0]

    @property
    def n_cols(self) -> int:
        return self._grid.shape[1]

    def in_bounds(self, location: Location) -> bool:
        return (0 <= location[0] < self.n_rows) and (0 <= location[1] < self.n_cols)

    def get(self, location: Location) -> Trace | None:
        if not self.in_bounds(location):
            raise ValueError(f"Location not in-bounds: {location}")
        return self._grid[location]

    def all_non_obstruction_locations(self) -> set[Location]:
        return {
            (row, col)
            for row in range(self.n_rows)
            for col in range(self.n_cols)
            if self._grid[row, col] != Trace.OBSTRUCTION
        }  # fmt: skip

    @override
    def __str__(self) -> str:
        return "\n".join("".join("." if value is None else str(value) for value in row) for row in self._grid)

    def cost(self) -> int:
        sum_cost = 0
        for row in range(self.n_rows):
            for col in range(self.n_cols):
                value: Trace | None = self._grid[row, col]
                if value is None or value == Trace.OBSTRUCTION:
                    continue
                position_factor = 1 + row + (1000 * col)
                tile_cost = value.cost * position_factor
                sum_cost += tile_cost
        return sum_cost

    def resolve(self):
        while True:
            found_new_trace = False
            for row in range(self.n_rows):
                for col in range(self.n_cols):
                    here = row, col
                    value: Trace | None = self._grid[here]
                    if value is not None:
                        continue
                    neighbor_directions_known = set[Direction]()
                    neighbor_directions_maybe = set[Direction]()
                    for direction in ALL_DIRECTIONS:
                        neighbor = _shift(here, direction)
                        if not self.in_bounds(neighbor):
                            continue
                        neighbor_value: Trace | None = self._grid[neighbor]
                        if neighbor_value is None:
                            neighbor_directions_maybe.add(direction)
                        else:
                            for neighbor_direction in neighbor_value.directions:
                                if _shift(neighbor, neighbor_direction) == here:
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
                                self._grid[here] = trace_candidate
                                found_new_trace = True
                                break
            if not found_new_trace:  # Stop when a full grid pass doesn't resolve any new traces
                return

    def copy_modify(self, location: Location, trace: Trace) -> Grid:
        copy_ = Grid(str(self))
        copy_._grid[location] = trace
        return copy_

    def get_circuit_members(self, start: Location) -> set[Location] | None:
        start_value = self.get(start)
        if start_value is None or start_value == Trace.OBSTRUCTION:
            return None
        members = set[Location]()
        here = start
        while True:
            members.add(here)
            here_value = self.get(here)
            if here_value is None:  # Found the end of the line
                return None
            if here_value == Trace.OBSTRUCTION:
                raise RuntimeError("Algorithm Error")
            next_location: Location | None = None
            for direction in here_value.directions:
                neighbor = _shift(here, direction)
                if neighbor in members:
                    continue
                if self._grid[neighbor] is None:
                    return None  # Found the end of the line; just quit early
                next_location = neighbor
            if next_location is None:  # It's a complete circuit with no ends
                return members
            here = next_location

    def find_one_end_of_line(self, start: Location) -> Location | None:
        start_value = self.get(start)
        if start_value is None or start_value == Trace.OBSTRUCTION:
            raise ValueError("Cannot follow a line from an un-repaired tile or an obstruction")
        used_locations = set[Location]()
        here = start
        while True:
            used_locations.add(here)
            here_value = self.get(here)
            if here_value is None:  # Found the end of the line
                return here
            if here_value == Trace.OBSTRUCTION:
                raise RuntimeError("Algorithm Error")
            next_location: Location | None = None
            for direction in here_value.directions:
                neighbor = _shift(here, direction)
                if neighbor in used_locations:
                    continue
                if self._grid[neighbor] is None:
                    return neighbor  # Found the end of the line; just quit early
                next_location = neighbor
            if next_location is None:  # It's a complete circuit with no ends
                return None
            here = next_location

    def check_circuit_state(self) -> CircuitState:
        circuit_members_from_start = self.get_circuit_members((0, 0))
        if circuit_members_from_start == self.all_non_obstruction_locations():
            return CircuitState.FULL_COVERAGE
        if circuit_members_from_start is not None:  # It is still a closed circuit, just not covering the grid
            return CircuitState.NON_COVERING
        checked = {(0, 0)}
        for row in range(self.n_rows):
            for col in range(self.n_cols):
                here: Location = row, col
                if here in checked:
                    continue
                if self.get_circuit_members(here) is not None:
                    return CircuitState.NON_COVERING
                checked.add(here)
        return CircuitState.NO_CIRCUITS


def _fill_circuit_r(grid: Grid, here: Location) -> Grid | None:
    grid.resolve()

    circuit_state = grid.check_circuit_state()
    if circuit_state == CircuitState.FULL_COVERAGE:  # Solved
        return grid
    elif circuit_state == CircuitState.NON_COVERING:  # Bad upstream choice, now unsolvable
        return None
    # else (NO_CIRCUITS) --> continue the search

    next_loc = grid.find_one_end_of_line(here)
    if next_loc is None:  # We're in a circuit, but it wasn't a solution
        return None

    neighbor_directions_known = set[Direction]()
    neighbor_directions_maybe = set[Direction]()
    for direction in ALL_DIRECTIONS:
        neighbor = _shift(next_loc, direction)
        if not grid.in_bounds(neighbor):
            continue
        neighbor_value = grid.get(neighbor)
        if neighbor_value is None:
            neighbor_directions_maybe.add(direction)
        else:
            for neighbor_direction in neighbor_value.directions:
                if _shift(neighbor, neighbor_direction) == next_loc:
                    neighbor_directions_known.add(direction)
                    break
    if len(neighbor_directions_known) != 1:
        return None  # Contradiction
    neighbor_direction_known = next(iter(neighbor_directions_known))
    trace_candidates = {
        Trace.with_directions({neighbor_direction_known, second_direction})
        for second_direction in neighbor_directions_maybe
    }
    for trace_candidate in trace_candidates:
        grid_modified = grid.copy_modify(next_loc, trace_candidate)
        if grid_solved := _fill_circuit_r(grid_modified, next_loc):
            return grid_solved
    return None


def fill_circuit(grid: Grid) -> Grid:
    if grid_solved := _fill_circuit_r(grid, (0, 0)):
        return grid_solved
    raise RuntimeError("Failed to fill circuit")


def main():
    input_str = load_input(DAY).strip()
    grid = Grid(input_str)

    grid.resolve()
    print(grid)
    answer1 = grid.cost()
    print(f"{answer1 = }")

    grid_filled = fill_circuit(grid)
    print(grid_filled)
    answer2 = grid_filled.cost()
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

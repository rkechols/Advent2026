import itertools
from collections import defaultdict
from collections.abc import Iterable
from typing import override

import numpy as np

from utils import load_input, product

DAY = 10
# DAY = 99

ROBOT = "@"
CRYSTAL = "#"
SHELTER = "S"
PATH = "."

type Location = tuple[int, int]
type Direction = tuple[int, int]

UP: Direction = (-1, 0)
DOWN: Direction = (1, 0)
LEFT: Direction = (0, -1)
RIGHT: Direction = (0, 1)

ALL_DIRECTIONS = {UP, DOWN, LEFT, RIGHT}


def _shift(location: Location, direction: Direction) -> Location:
    return location[0] + direction[0], location[1] + direction[1]


type Scenario = tuple[Location, ...]


def _standardize_scenario(scenario: Iterable[Location]) -> Scenario:
    return tuple(sorted(scenario))


class Region:
    def __init__(self, input_str: str):
        super().__init__()
        self._grid = np.array([
            list(line)
            for line in input_str.strip().splitlines()
        ])  # fmt: skip

    @property
    def n_rows(self) -> int:
        return self._grid.shape[0]

    @property
    def n_cols(self) -> int:
        return self._grid.shape[1]

    @override
    def __str__(self) -> str:
        return "\n".join("".join("." if value is None else str(value) for value in row) for row in self._grid)

    def find(self, value: str) -> set[Location]:
        matches = set[Location]()
        for row in range(1, self.n_rows - 1):
            for col in range(1, self.n_cols - 1):
                here = row, col
                if self._grid[here] == value:
                    matches.add(here)
        return matches

    def count_per_segment(self) -> list[dict[str, int]]:
        counts: list[dict[str, int]] = []
        segments: list[set[Location]] = []
        for starting_point in self.find(ROBOT):
            if any(starting_point in segment for segment in segments):
                continue
            segment = set[Location]()
            to_check = {starting_point}
            count_dict: dict[str, int] = defaultdict(int)
            while to_check:
                next_to_check = set[Location]()
                for here in to_check:
                    segment.add(here)
                    here_value = str(self._grid[here])
                    if here_value in {ROBOT, SHELTER}:
                        count_dict[here_value] += 1
                    for direction in ALL_DIRECTIONS:
                        neighbor = _shift(here, direction)
                        if neighbor in segment or self._grid[neighbor] == CRYSTAL:
                            continue
                        next_to_check.add(neighbor)
                to_check = next_to_check
            counts.append(dict(count_dict))
            segments.append(segment)
        return counts

    def _min_moves_to_shelter_individual(self, start: Location) -> int:
        visited = set[Location]()
        to_check = {start}
        for step in itertools.count():
            next_to_check = set[Location]()
            for here in to_check:
                visited.add(here)
                here_value = str(self._grid[here])
                if here_value == SHELTER:
                    print(f"{step = }")
                    return step
                for direction in ALL_DIRECTIONS:
                    neighbor = _shift(here, direction)
                    if neighbor in visited or self._grid[neighbor] == CRYSTAL:
                        continue
                    next_to_check.add(neighbor)
            if not next_to_check:
                break
            to_check = next_to_check
        raise RuntimeError("Algorithm Error: never found shelter")

    def get_min_moves_to_shelters_individual(self) -> int:
        # Assumes 1 Robot per segment, which can be checked with `count_per_segment`
        return sum(self._min_moves_to_shelter_individual(robot) for robot in self.find(ROBOT))

    def get_min_moves_to_shelters_broadcast(self) -> int:
        robots = _standardize_scenario(self.find(ROBOT))
        win_scenario = _standardize_scenario(self.find(SHELTER))
        # Track a set of "alternate universes";
        # where all the robots could be at the current step, given any possible broadcast history
        scenarios = {robots}
        all_scenarios_seen = set[Scenario]()
        for step in itertools.count():
            # Check if we have a solution
            for scenario in scenarios:
                if scenario == win_scenario:
                    print(f"{step = }")
                    return step
            # Advance one timestep
            new_scenarios = set[Scenario]()
            for scenario in scenarios:
                all_scenarios_seen.add(scenario)
                for direction in ALL_DIRECTIONS:
                    new_robot_locations = set[Location]()
                    for robot in scenario:
                        robot_new = _shift(robot, direction)
                        if self._grid[robot_new] == CRYSTAL:
                            robot_new = robot  # Trying to move into a wall means the robot stays put
                        new_robot_locations.add(robot_new)
                    new_scenario = _standardize_scenario(new_robot_locations)
                    if new_scenario in all_scenarios_seen:  # This movement would just waste time
                        continue
                    new_scenarios.add(new_scenario)
            scenarios = new_scenarios
        raise RuntimeError("Algorithm Error: never found all shelters at once")


def main():
    input_str = load_input(DAY).strip()
    regions = [Region(s) for s in input_str.split("\n\n")]

    answer1 = product(r.get_min_moves_to_shelters_individual() for r in regions)
    print(f"{answer1 = }")

    answer2 = product(r.get_min_moves_to_shelters_broadcast() for r in regions)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

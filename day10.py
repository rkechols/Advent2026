import dataclasses
import heapq
import itertools
from collections import defaultdict
from collections.abc import Iterable
from typing import NamedTuple, override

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

INF = float("inf")


def _shift(location: Location, direction: Direction) -> Location:
    return location[0] + direction[0], location[1] + direction[1]


type LocationCollection = tuple[Location, ...]


def _standardize_location_collection(scenario: Iterable[Location]) -> LocationCollection:
    return tuple(sorted(scenario))


@dataclasses.dataclass(slots=True, frozen=True)
class Scenario:
    step: int
    robots: LocationCollection
    seen: set[LocationCollection]

    def __lt__(self, other: Scenario) -> bool:
        return self.step < other.step


class QueueElement(NamedTuple):
    # Field order determines how they're sorted in the queue
    sort_key: int
    scenario: Scenario
    bound: int
    hypothetical_minimum: int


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

    def get_min_moves_to_shelters_individual(self) -> list[int]:
        # Assumes 1 Robot per segment, which can be checked with `count_per_segment`
        return [self._min_moves_to_shelter_individual(robot) for robot in self.find(ROBOT)]

    def _scenario_to_queue_element(self, scenario: Scenario) -> QueueElement:
        min_moves_per_robot = [
            self._min_moves_to_shelter_individual(robot)
            for robot in scenario.robots
        ]  # fmt: skip
        hypothetial_minimum = max(min_moves_per_robot)  # Maybe moving the slowest robot directly there works
        # Moving each robot 1 at a time has got to be slower than simultaneous... right?
        bound = sum(min_moves_per_robot)
        return QueueElement(
            scenario=scenario,
            hypothetical_minimum=hypothetial_minimum,
            bound=bound,
            sort_key=(scenario.step + 1) * hypothetial_minimum,
        )

    def _scenario_neighbors(self, scenario: Scenario) -> set[LocationCollection]:
        new_scenarios_locations = set[LocationCollection]()
        for direction in ALL_DIRECTIONS:
            new_robot_locations = set[Location]()
            for robot in scenario.robots:
                robot_new = _shift(robot, direction)
                if self._grid[robot_new] == CRYSTAL:
                    robot_new = robot  # Trying to move into a wall means the robot stays put
                new_robot_locations.add(robot_new)
            new_locations = _standardize_location_collection(new_robot_locations)
            if new_locations in scenario.seen:  # Don't loop back to a configuration we've done before
                continue
            new_scenarios_locations.add(new_locations)
        return new_scenarios_locations

    def get_min_moves_to_shelters_broadcast(self) -> int:
        robots = _standardize_location_collection(self.find(ROBOT))
        win_locations = _standardize_location_collection(self.find(SHELTER))

        best_per_location_config: dict[LocationCollection, int] = {}

        start_scenario = Scenario(step=0, robots=robots, seen={robots})
        start_element = self._scenario_to_queue_element(start_scenario)
        q = [start_element]  # Priority queue via heapq
        best_per_location_config[start_element.scenario.robots] = start_element.scenario.step
        fastest_solve_seen = start_element.bound
        while q:
            queue_element = heapq.heappop(q)
            # Check if this is a win scenario
            if queue_element.scenario.robots == win_locations:
                # Record its score, if it's an improvement
                if queue_element.scenario.step < fastest_solve_seen:
                    fastest_solve_seen = queue_element.scenario.step
                    print(f"{fastest_solve_seen = }")
                continue  # Don't branch
            # Ignore scenarios that have no chance of beating something we've already found
            if (
                queue_element.hypothetical_minimum > fastest_solve_seen
                or best_per_location_config.get(queue_element.scenario.robots, INF) < queue_element.scenario.step
            ):
                continue
            # Advance this scenario by 1 timestep, branching into multiple possibilities
            to_queue: list[Scenario] = []
            for updated_locations in self._scenario_neighbors(queue_element.scenario):
                new_scenario = Scenario(
                    step=queue_element.scenario.step + 1,
                    robots=updated_locations,
                    seen=queue_element.scenario.seen | {updated_locations},
                )
                if updated_locations == win_locations:
                    # If one option is a win scenario, then ignore other options
                    to_queue = [new_scenario]
                    break
                to_queue.append(new_scenario)
            for new_scenario in to_queue:
                new_element = self._scenario_to_queue_element(new_scenario)
                # Ignore scenarios that have no chance of beating something we've already found
                if (
                    new_element.hypothetical_minimum > fastest_solve_seen
                    or best_per_location_config.get(new_scenario.robots, INF) < new_scenario.step
                ):
                    continue
                if new_scenario.step < best_per_location_config.get(new_scenario.robots, INF):
                    best_per_location_config[new_scenario.robots] = new_scenario.step
                heapq.heappush(q, new_element)
        # if fastest_solve_seen == start_element.bound:
        #     raise RuntimeError("Algorithm Error: queue ran out without finding a solution")
        return fastest_solve_seen


def main():
    input_str = load_input(DAY).strip()
    regions = [Region(s) for s in input_str.split("\n\n")]

    answer1 = product(sum(r.get_min_moves_to_shelters_individual()) for r in regions)
    print(f"{answer1 = }")

    answer2 = product(r.get_min_moves_to_shelters_broadcast() for r in regions)
    print(f"{answer2 = }")
    # 2967552 is TOO LOW


if __name__ == "__main__":
    main()

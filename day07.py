import dataclasses
import re
from collections.abc import Sequence
from pprint import pprint

import numpy as np

from utils import format_tuple, load_input

DAY = 7

SHOVEL = "SHOVEL"
X = "X"


@dataclasses.dataclass
class Fact:
    item: str


@dataclasses.dataclass
class IsAt(Fact):
    location: tuple[int, int]


@dataclasses.dataclass
class IsShiftedFrom(Fact):
    vector: tuple[int, int]
    from_item: str


@dataclasses.dataclass
class IsBetween(Fact):
    other_item1: str
    other_item2: str


class _Solver:
    def __init__(self, facts: Sequence[Fact]):
        super().__init__()
        self.facts = facts
        self._known_locations: dict[str, tuple[int, int]] = {}

    def get_location(self, item: str) -> tuple[int, int] | None:
        if loc := self._known_locations.get(item):
            return loc
        for fact in self.facts:
            if fact.item != item:
                continue
            if isinstance(fact, IsAt):
                loc = fact.location
            elif isinstance(fact, IsShiftedFrom):
                reference_location = self.get_location(fact.from_item)
                if reference_location is None:
                    continue
                item_np = np.array(reference_location) + np.array(fact.vector)
                item_x, item_y = map(int, item_np)
                loc = item_x, item_y
            elif isinstance(fact, IsBetween):
                other_item1 = self.get_location(fact.other_item1)
                if other_item1 is None:
                    continue
                other_item2 = self.get_location(fact.other_item2)
                if other_item2 is None:
                    continue
                item_np = (np.array(other_item1) + np.array(other_item2)) // 2
                item_x, item_y = map(int, item_np)
                loc = item_x, item_y
            else:
                raise TypeError(f"Unknown fact class: {type(fact)}")
            self._known_locations[item] = loc
            return loc
        return None

    def settle_all_locations(self):
        facts_remaining = list(self.facts)
        while True:
            facts_still_remaining: list[Fact] = []
            for fact in facts_remaining:
                if isinstance(fact, IsShiftedFrom):
                    loc_end = self.get_location(fact.item)
                    loc_start = self.get_location(fact.from_item)
                    if loc_end is not None and loc_start is not None:
                        continue
                    elif loc_end is None and loc_start is not None:
                        vector = np.array(fact.vector)
                        item_to_solve = fact.item
                    elif loc_end is not None and loc_start is None:
                        loc_start, loc_end = loc_end, loc_start
                        vector = -1 * np.array(fact.vector)
                        item_to_solve = fact.from_item
                    else:
                        facts_still_remaining.append(fact)
                        continue
                    x, y = map(int, np.array(loc_start) + vector)
                    self._known_locations[item_to_solve] = x, y
                elif isinstance(fact, IsBetween):
                    loc_middle = self.get_location(fact.item)
                    loc_end1 = self.get_location(fact.other_item1)
                    loc_end2 = self.get_location(fact.other_item2)
                    if loc_end1 is not None and loc_middle is not None and loc_end2 is not None:
                        continue
                    elif loc_end1 is not None and loc_middle is None and loc_end2 is not None:
                        x, y = map(int, (np.array(loc_end1) + np.array(loc_end2)) // 2)
                        item_solved = fact.item
                    elif loc_end1 is not None and loc_middle is not None and loc_end2 is None:
                        loc_middle_arr = np.array(loc_middle)
                        diff_vector = loc_middle_arr - np.array(loc_end1)
                        x, y = map(int, loc_middle_arr + diff_vector)
                        item_solved = fact.other_item2
                    elif loc_end1 is None and loc_middle is not None and loc_end2 is not None:
                        loc_middle_arr = np.array(loc_middle)
                        diff_vector = loc_middle_arr - np.array(loc_end2)
                        x, y = map(int, loc_middle_arr + diff_vector)
                        item_solved = fact.other_item1
                    else:
                        facts_still_remaining.append(fact)
                        continue
                    self._known_locations[item_solved] = x, y
                elif isinstance(fact, IsAt):
                    self._known_locations[fact.item] = fact.location
                else:
                    raise TypeError(f"Unknown fact class: {type(fact)}")

            # Check if we're done, stalled, or should keep going
            n_facts_still_remaining = len(facts_still_remaining)
            if n_facts_still_remaining < 1:
                return
            if n_facts_still_remaining == len(facts_remaining):
                print(
                    f"WARNING: fact resolution stalled; {n_facts_still_remaining} of {len(self.facts)} remain unresolved"
                )
                pprint(facts_still_remaining)
                return
            facts_remaining = facts_still_remaining


def main():
    input_str = load_input(DAY).strip()
    facts: list[Fact] = []
    for line in input_str.splitlines():
        if match := re.fullmatch(r"([A-Z]+) is at (\d+),(\d+)", line):
            item = match.group(1)
            location = int(match.group(2)), int(match.group(3))
            fact = IsAt(item, location)
        elif match := re.fullmatch(r"([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)", line):
            item = match.group(1)
            vector = int(match.group(2)), int(match.group(3))
            from_item = match.group(4)
            fact = IsShiftedFrom(item, vector, from_item=from_item)
        elif match := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            item, other_item1, other_item2 = match.groups()
            fact = IsBetween(item, other_item1=other_item1, other_item2=other_item2)
        else:
            raise RuntimeError(f"Fact line did not match known regex: {line}")
        facts.append(fact)

    solver = _Solver(facts)

    shovel_location = solver.get_location(SHOVEL)
    if shovel_location is None:
        raise RuntimeError(f"{SHOVEL} not found")
    print(f"shovel_location = {format_tuple(shovel_location)}")

    solver.settle_all_locations()
    x_location = solver.get_location(X)
    if x_location is None:
        raise RuntimeError(f"{X} not found")
    print(f"x_location = {format_tuple(x_location)}")


if __name__ == "__main__":
    main()

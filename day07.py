import dataclasses
import re
from functools import cache

import numpy as np

from utils import format_tuple, load_input

DAY = 7

SHOVEL = "SHOVEL"


@dataclasses.dataclass
class IsAt:
    location: tuple[int, int]


@dataclasses.dataclass
class IsShiftedFrom:
    vector: tuple[int, int]
    from_item: str


@dataclasses.dataclass
class IsBetween:
    other_item1: str
    other_item2: str


type Fact = IsAt | IsShiftedFrom | IsBetween


class _Solver:
    def __init__(self, facts: dict[str, Fact]):
        super().__init__()
        self.facts = facts

    @cache  # noqa: B019
    def resolve_location(self, item: str) -> tuple[int, int]:
        fact = self.facts[item]
        if isinstance(fact, IsAt):
            return fact.location
        elif isinstance(fact, IsShiftedFrom):
            reference_location = self.resolve_location(fact.from_item)
            item_np = np.array(reference_location) + np.array(fact.vector)
            item_x, item_y = map(int, item_np)
            return item_x, item_y
        else:  # isinstance(fact, IsBetween)
            other_item1 = self.resolve_location(fact.other_item1)
            other_item2 = self.resolve_location(fact.other_item2)
            item_np = (np.array(other_item1) + np.array(other_item2)) // 2
            item_x, item_y = map(int, item_np)
            return item_x, item_y


def main():
    input_str = load_input(DAY).strip()
    facts: dict[str, Fact] = {}
    for line in input_str.splitlines():
        if match := re.fullmatch(r"([A-Z]+) is at (\d+),(\d+)", line):
            item = match.group(1)
            location = int(match.group(2)), int(match.group(3))
            fact = IsAt(location)
        elif match := re.fullmatch(r"([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)", line):
            item = match.group(1)
            vector = int(match.group(2)), int(match.group(3))
            from_item = match.group(4)
            fact = IsShiftedFrom(vector, from_item=from_item)
        elif match := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            item, other_item1, other_item2 = match.groups()
            fact = IsBetween(other_item1=other_item1, other_item2=other_item2)
        else:
            raise RuntimeError(f"Fact line did not match known regex: {line}")
        facts[item] = fact

    solver = _Solver(facts)
    shovel_location = solver.resolve_location(SHOVEL)
    print(f"shovel_location = {format_tuple(shovel_location)}")


if __name__ == "__main__":
    main()

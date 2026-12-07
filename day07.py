import dataclasses
import re
from abc import ABC
from typing import override

import z3

from utils import format_tuple, load_input

DAY = 7

SHOVEL = "SHOVEL"
X = "X"


@dataclasses.dataclass
class Fact(ABC):
    item: str

    def items_referenced(self) -> set[str]:
        return {self.item}


@dataclasses.dataclass
class IsAt(Fact):
    location: tuple[int, int]


@dataclasses.dataclass
class IsShiftedFrom(Fact):
    vector: tuple[int, int]
    from_item: str

    @override
    def items_referenced(self) -> set[str]:
        return super().items_referenced() | {self.from_item}


@dataclasses.dataclass
class IsBetween(Fact):
    other_item1: str
    other_item2: str

    @override
    def items_referenced(self) -> set[str]:
        return super().items_referenced() | {self.other_item1, self.other_item2}


type PointZ3 = list[z3.ArithRef]


def item_to_z3(item: str) -> PointZ3:
    return z3.RealVector(item, 2)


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

    # Dedupe by collecting into a set
    all_items = {
        item
        for fact in facts
        for item in fact.items_referenced()
    }  # fmt: skip
    # Then declare the z3 ref for each
    symbols = {item: item_to_z3(item) for item in all_items}

    solver = z3.Solver()
    for fact in facts:
        item_z3 = symbols[fact.item]
        if isinstance(fact, IsAt):
            for i in range(2):
                solver.add(item_z3[i] == fact.location[i])
        elif isinstance(fact, IsShiftedFrom):
            from_item_z3 = symbols[fact.from_item]
            for i in range(2):
                solver.add(item_z3[i] == from_item_z3[i] + fact.vector[i])
        elif isinstance(fact, IsBetween):
            other_item1_z3 = symbols[fact.other_item1]
            other_item2_z3 = symbols[fact.other_item2]
            for i in range(2):
                solver.add(item_z3[i] * 2 == other_item1_z3[i] + other_item2_z3[i])
        else:
            raise TypeError(f"Unknown fact class: {type(fact)}")
    result = solver.check()
    if result != z3.sat:
        raise RuntimeError(f"Z3 failed to solve ({result})")
    solution = solver.model()
    shovel = tuple(solution.eval(symbols[SHOVEL][i]) for i in range(2))
    print(f"shovel = {format_tuple(shovel)}")  # pyright: ignore[reportArgumentType]
    quantum = tuple(solution.eval(symbols[X][i]) for i in range(2))
    print(f"quantum = {format_tuple(quantum)}")  # pyright: ignore[reportArgumentType]


if __name__ == "__main__":
    main()

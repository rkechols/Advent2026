import dataclasses
import re
from abc import ABC, abstractmethod
from typing import Literal, override

from utils import load_input

DAY = 11


@dataclasses.dataclass
class Condition:
    operator: Literal["<", ">"]
    threshold: int

    def is_satisfied(self, acc: int) -> bool:
        if self.operator == "<":
            return acc < self.threshold
        else:  # ">"
            return acc > self.threshold

    @classmethod
    def parse(cls, s: str) -> Condition | None:
        match = re.fullmatch(r".* if acc ([<>]) (-?\d+)", s)
        if not match:
            return None
        operator, threshold_str = match.groups()
        return Condition(
            operator=operator,  # pyright: ignore[reportArgumentType]
            threshold=int(threshold_str),
        )


@dataclasses.dataclass
class Instruction(ABC):
    condition: Condition | None

    @abstractmethod
    def execute(self, acc: int) -> int:
        raise NotImplementedError("Child class must implement")


@dataclasses.dataclass
class Add(Instruction):
    addend: int

    @override
    def execute(self, acc: int) -> int:
        if self.condition is not None and not self.condition.is_satisfied(acc):
            return acc
        return acc + self.addend


@dataclasses.dataclass
class Subtract(Instruction):
    minuend: int

    @override
    def execute(self, acc: int) -> int:
        if self.condition is not None and not self.condition.is_satisfied(acc):
            return acc
        return self.minuend - acc


def main():
    input_str = load_input(DAY).strip()
    instructions: list[Instruction] = []
    for line in input_str.splitlines():
        line = line.removeprefix("acc = ")  # noqa: PLW2901
        condition = Condition.parse(line)
        if match := re.match(r"acc \+ (-?\d+)", line):
            instruction = Add(condition=condition, addend=int(match.group(1)))
        elif match := re.match(r"(-?\d+) - acc", line):
            instruction = Subtract(condition=condition, minuend=int(match.group(1)))
        else:
            raise RuntimeError(f"Failed to parse line: {line!r}")
        instructions.append(instruction)

    acc = 2026
    for instruction in instructions:
        acc = instruction.execute(acc)
    print(f"{acc = }")


if __name__ == "__main__":
    main()

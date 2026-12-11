import dataclasses
import re
from abc import ABC, abstractmethod
from typing import Literal, override

from tqdm import tqdm

from utils import load_input

DAY = 11
# DAY = 99

TARGET = 2026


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

    @abstractmethod
    def inverse(self, acc_out: int) -> set[int]:
        raise NotImplementedError("Child class must implement")


@dataclasses.dataclass
class Add(Instruction):
    addend: int

    @override
    def execute(self, acc: int) -> int:
        if self.condition is not None and not self.condition.is_satisfied(acc):
            return acc
        return acc + self.addend

    @override
    def inverse(self, acc_out: int) -> set[int]:
        acc_in = acc_out - self.addend  # Input value, if the rule did take effect
        if self.condition is None:
            return {acc_in}
        options = set[int]()
        if self.condition.is_satisfied(acc_in):
            options.add(acc_in)
        if not self.condition.is_satisfied(acc_out):
            options.add(acc_out)
        return options


@dataclasses.dataclass
class Subtract(Instruction):
    minuend: int

    @override
    def execute(self, acc: int) -> int:
        if self.condition is not None and not self.condition.is_satisfied(acc):
            return acc
        return self.minuend - acc

    @override
    def inverse(self, acc_out: int) -> set[int]:
        acc_in = self.minuend - acc_out  # Input value, if the rule did take effect
        if self.condition is None:
            return {acc_in}
        options = set[int]()
        if self.condition.is_satisfied(acc_in):
            options.add(acc_in)
        if not self.condition.is_satisfied(acc_out):
            options.add(acc_out)
        return options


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

    acc = TARGET
    for instruction in instructions:
        acc = instruction.execute(acc)
    answer1 = acc
    print(f"{answer1 = }")

    acc_options = {TARGET}
    progress = tqdm(reversed(instructions), total=len(instructions))
    for instruction in progress:
        progress.set_description(f"{len(acc_options) = }")
        acc_options_new = set[int]()
        for acc in acc_options:
            acc_options_new.update(instruction.inverse(acc))
        acc_options = acc_options_new
    answer2 = len(acc_options)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

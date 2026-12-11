import dataclasses
import re
from abc import ABC, abstractmethod
from typing import Literal, override

from utils import load_input

DAY = 11

TARGET = 2026


@dataclasses.dataclass
class Condition:
    operator: Literal["<", ">"]
    threshold: int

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

    def is_satisfied(self, acc: int) -> bool:
        if self.operator == "<":
            return acc < self.threshold
        else:  # ">"
            return acc > self.threshold


class RangeSet:
    def __init__(self, ranges: list[range]):
        super().__init__()
        ranges = [r for r in ranges if len(r) >= 1]
        if len(ranges) <= 1:
            self._ranges = ranges
            return
        r_first, *r_others = sorted(ranges, key=lambda r: (r.start, r.stop))
        ranges_curated = [r_first]
        for r in r_others:
            r_latest = ranges_curated[-1]
            if r.start > r_latest.stop:  # There's a gap; don't merge
                ranges_curated.append(r)
                continue
            # Some degree of overlap; merge them
            # (This logic is simplified because of the sort order)
            start = r_latest.start
            stop = max(r_latest.stop, r.stop)
            ranges_curated[-1] = range(start, stop)
        self._ranges = ranges_curated

    @override
    def __repr__(self) -> str:
        range_strings = [
            str(r.start) if len(r) == 1 else f"[{r.start},{r.stop - 1}]"
            for r in self._ranges
        ]  # fmt: skip
        return "{" + ", ".join(range_strings) + "}"

    def __len__(self) -> int:
        return sum(len(r) for r in self._ranges)

    def __add__(self, other: int | RangeSet) -> RangeSet:
        if isinstance(other, RangeSet):
            return RangeSet(self._ranges + other._ranges)
        new_range_set = RangeSet([])  # Bypass curation that happens in __init__
        new_range_set._ranges = [
            range(r.start + other, r.stop + other)
            for r in self._ranges
        ]  # fmt: skip
        return new_range_set

    def __sub__(self, other: int) -> RangeSet:
        return self + (other * -1)

    def times_negative_one(self) -> RangeSet:
        new_range_set = RangeSet([])  # Bypass curation that happens in __init__
        new_range_set._ranges = [
            range((r.stop - 1) * -1, (r.start * -1) + 1)
            for r in reversed(self._ranges)
        ]  # fmt: skip
        return new_range_set

    def where_satisfies_condition(self, condition: Condition) -> RangeSet:
        new_ranges: list[range] = []
        if condition.operator == "<":
            for r in self._ranges:
                if r.stop <= condition.threshold:
                    new_ranges.append(r)
                    continue
                if r.start < condition.threshold:
                    new_ranges.append(range(r.start, condition.threshold))
                # else: completely drop this range
                break  # All higher ranges are also totally excluded, so just stop here
        else:  # ">"
            for r in reversed(self._ranges):
                if r.start > condition.threshold:
                    new_ranges.append(r)
                    continue
                if r.stop - 1 > condition.threshold:
                    new_ranges.append(range(condition.threshold + 1, r.stop))
                break  # All lower ranges are also totally excluded, so just stop here
                # else: completely drop this range
            new_ranges.reverse()
        new_range_set = RangeSet([])  # Bypass curation that happens in __init__
        new_range_set._ranges = new_ranges
        return new_range_set

    def where_fails_condition(self, condition: Condition) -> RangeSet:
        new_ranges: list[range] = []
        if condition.operator == "<":
            # Keep values that satisfy ">="
            for r in reversed(self._ranges):
                if r.start >= condition.threshold:
                    new_ranges.append(r)
                    continue
                if r.stop > condition.threshold:
                    new_ranges.append(range(condition.threshold, r.stop))
                break  # All lower ranges are also totally excluded, so just stop here
                # else: completely drop this range
            new_ranges.reverse()
        else:  # ">"
            # Keep values that satisfy "<="
            for r in self._ranges:
                if r.stop - 1 <= condition.threshold:
                    new_ranges.append(r)
                    continue
                if r.start <= condition.threshold:
                    new_ranges.append(range(r.start, condition.threshold + 1))
                # else: completely drop this range
                break  # All higher ranges are also totally excluded, so just stop here
        new_range_set = RangeSet([])  # Bypass curation that happens in __init__
        new_range_set._ranges = new_ranges
        return new_range_set


@dataclasses.dataclass
class Instruction(ABC):
    condition: Condition | None

    @abstractmethod
    def execute(self, acc: int) -> int:
        raise NotImplementedError("Child class must implement")

    @abstractmethod
    def inverse(self, acc_out: RangeSet) -> RangeSet:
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
    def inverse(self, acc_out: RangeSet) -> RangeSet:
        acc_in = acc_out - self.addend  # Input value, if the rule did take effect
        if self.condition is None:
            return acc_in
        options = acc_in.where_satisfies_condition(self.condition)
        options += acc_out.where_fails_condition(self.condition)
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
    def inverse(self, acc_out: RangeSet) -> RangeSet:
        # acc_in = self.minuend - acc_out
        acc_in = (acc_out - self.minuend).times_negative_one()  # Input value, if the rule did take effect
        if self.condition is None:
            return acc_in
        options = acc_in.where_satisfies_condition(self.condition)
        options += acc_out.where_fails_condition(self.condition)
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

    acc_options = RangeSet([range(TARGET, TARGET + 1)])
    for instruction in reversed(instructions):
        acc_options = instruction.inverse(acc_options)
    answer2 = len(acc_options)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

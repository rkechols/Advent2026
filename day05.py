import re
from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import override

from utils import load_input

DAY = 5

RE_BUTTON = re.compile(r"\[([^\]]+)]")

RE_APPEND = re.compile(r"(\d+)")
RE_MULTIPLY = re.compile(r"\*(\d+)")
RE_DIVIDE = re.compile(r"/(\d+)")
RE_REPLACE = re.compile(r"(\d+)->(\d+)")
RE_OCTAL = re.compile("oct")
RE_BACKSPACE = re.compile("bksp")


class Button(ABC):
    @abstractmethod
    def apply(self, operand: str) -> str:
        raise NotImplementedError("Must be implemented by child class")


class Append(Button):
    def __init__(self, number: str):
        super().__init__()
        self.number = number

    @override
    def apply(self, operand: str) -> str:
        if operand == "0":
            return self.number
        return operand + self.number


class Multiply(Button):
    def __init__(self, number: str):
        super().__init__()
        self.number = number

    @override
    def apply(self, operand: str) -> str:
        return str(int(operand) * int(self.number))


class Divide(Button):
    def __init__(self, number: str):
        super().__init__()
        self.number = number

    @override
    def apply(self, operand: str) -> str:
        return str(int(operand) // int(self.number))


class Replace(Button):
    def __init__(self, old: str, new: str):
        super().__init__()
        self.old = old
        self.new = new

    @override
    def apply(self, operand: str) -> str:
        return operand.replace(self.old, self.new)


class Octal(Button):
    def __init__(self):
        super().__init__()

    @override
    def apply(self, operand: str) -> str:
        x = int(operand)
        return f"{x:o}"


class Backspace(Button):
    def __init__(self):
        super().__init__()

    @override
    def apply(self, operand: str) -> str:
        if len(operand) <= 1:
            return "0"
        return operand[:-1]


def _parse(input_str: str) -> list[Button]:
    buttons_deduped = set[str](RE_BUTTON.findall(input_str))
    buttons_parsed: list[Button] = []
    for button_str in buttons_deduped:
        if match := RE_APPEND.fullmatch(button_str):
            button = Append(match.group(1))
        elif match := RE_MULTIPLY.fullmatch(button_str):
            button = Multiply(match.group(1))
        elif match := RE_DIVIDE.fullmatch(button_str):
            button = Divide(match.group(1))
        elif match := RE_REPLACE.fullmatch(button_str):
            button = Replace(match.group(1), match.group(2))
        elif match := RE_OCTAL.fullmatch(button_str):
            button = Octal()
        elif match := RE_BACKSPACE.fullmatch(button_str):
            button = Backspace()
        else:
            raise RuntimeError(f"No button regex matched: {button_str = }")
        buttons_parsed.append(button)
    return buttons_parsed


def _sum_possibilities(buttons: Sequence[Button], *, max_presses: int | None, max_digits: int | None) -> int:
    numbers_possible_all = {"0"}
    numbers_possible_prev = numbers_possible_all
    presses_used = 0
    while True:
        new_options = set[str]()
        for operand in numbers_possible_prev:
            for button in buttons:
                new_number = button.apply(operand)
                if max_digits is not None and len(new_number) > max_digits:
                    continue
                new_options.add(new_number)
        if new_options.issubset(numbers_possible_all):
            break
        numbers_possible_all |= new_options
        numbers_possible_prev = new_options
        presses_used += 1
        if max_presses is not None and presses_used >= max_presses:
            break
    return sum(map(int, numbers_possible_all))


def main():
    input_str = load_input(DAY).strip()
    buttons = _parse(input_str)

    answer1 = _sum_possibilities(buttons, max_presses=3, max_digits=None)
    print(f"{answer1 = }")

    answer2 = _sum_possibilities(buttons, max_presses=None, max_digits=4)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

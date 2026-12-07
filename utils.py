from collections.abc import Iterable
from pathlib import Path

INPUTS_DIR = Path(__file__).parent / "inputs"


def load_input(day: int) -> str:
    input_file_path = INPUTS_DIR / f"day{day:02d}.txt"
    return input_file_path.read_text()


def product(iterable: Iterable[int]) -> int:
    p = 1
    for x in iterable:
        p *= x
    return p


def format_tuple(loc: tuple[int, ...]) -> str:
    return ",".join(map(str, loc))

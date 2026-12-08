import math
from functools import cache

from utils import load_input

DAY = 8

SHIFT = 100000000000000


def main():
    input_str = load_input(DAY).strip()
    seed_line, password_start_line, password_length_line = input_str.splitlines()
    seed = seed_line.split(":", maxsplit=1)[1].strip()
    password_start = int(password_start_line.split(":", maxsplit=1)[1].strip()) - 1  # Convert to 0-indexed
    password_length = int(password_length_line.split(":", maxsplit=1)[1].strip())
    password_end = password_start + password_length

    seed_length = len(seed)

    def _length_at_level(level: int) -> int:
        """Triangular numbers, shifted by seed length"""
        return seed_length + ((level + level**2) // 2)

    def _level_of(target: int) -> int:
        """
        Inverse of the triangular number formula
        ---
        target = seed_length + ((i + i^2) / 2)
        target - seed_length = (i + i^2) / 2
        2(target - seed_length) = i + i^2
        0 = i^2 + i + 2(seed_length - target)
        i = (-1 + sqrt(1 + 8(target - seed_length))) / 2
        """
        level = (-1 + math.sqrt(1 + 8 * (target - seed_length))) / 2
        return math.ceil(level)

    @cache
    def _char_at_index(i: int) -> str:
        if i < seed_length:
            return seed[i]
        level = _level_of(i + 1)
        level_end = _length_at_level(level)
        index_within_copied_sequence = (level_end - i) - 1
        index_copied_from = (level - 1) + index_within_copied_sequence
        return _char_at_index(index_copied_from)

    answer1 = "".join(_char_at_index(i) for i in range(password_start, password_end))
    print(f"{answer1 = }")

    answer2 = "".join(_char_at_index(i) for i in range(password_start + SHIFT, password_end + SHIFT))
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

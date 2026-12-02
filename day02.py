from collections import Counter

from utils import load_input

DAY = 2
CYCLE = "roygbv"
COLOR_TO_INDEX = {c: i for i, c in enumerate(CYCLE)}
N = len(CYCLE)


def _get_distance(program: str) -> int:
    index = 0
    for c in program:
        index_target = COLOR_TO_INDEX[c]
        diff = index_target - (index % N)
        if diff <= 0:  # wrap-around
            diff += N
        index += diff
    return index


def main():
    program = load_input(DAY).strip()
    answer1 = _get_distance(program)
    print("part 1:", answer1)

    color_counts = Counter(program)
    new_program: list[str] = []
    for i in range(N):
        c = CYCLE[-i]
        new_program += [c] * color_counts[c]
    answer2 = _get_distance("".join(new_program))
    print("part 2:", answer2)


if __name__ == "__main__":
    main()

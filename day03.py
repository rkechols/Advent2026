from collections import defaultdict

import numpy as np

from utils import load_input

DAY = 3
TREE = "#"


def _part1(trees: dict[int, set[int]]) -> int:
    last_row = max(trees.keys())
    count = 0
    for row_top, trees_in_row in trees.items():
        if row_top == last_row:
            continue
        trees_in_row = sorted(trees_in_row)  # noqa: PLW2901
        n_trees_in_row = len(trees_in_row)
        if n_trees_in_row < 2:  # Have to have 2 trees in the same row to make a square
            continue
        for i_left in range(n_trees_in_row - 1):
            col_left = trees_in_row[i_left]
            for i_right in range(i_left + 1, n_trees_in_row):
                col_right = trees_in_row[i_right]
                width = col_right - col_left
                row_bottom = row_top + width
                if row_bottom > last_row:
                    break
                trees_in_row_bottom = trees.get(row_bottom, set())
                if col_left in trees_in_row_bottom and col_right in trees_in_row_bottom:
                    count += 1
    return count


def _part2(trees: dict[int, set[int]]) -> int:
    last_row = max(trees.keys())
    count = 0
    for anchor_row, trees_in_anchor_row in trees.items():
        if anchor_row == last_row:
            continue
        trees_in_anchor_row = sorted(trees_in_anchor_row)  # noqa: PLW2901
        for anchor_col in trees_in_anchor_row:
            for other_row, trees_in_other_row in trees.items():
                if other_row < anchor_row:
                    continue
                for other_col in trees_in_other_row:
                    if other_col <= anchor_col:
                        continue
                    anchor_point = np.array([anchor_row, anchor_col])
                    other_point = np.array([other_row, other_col])
                    vector = other_point - anchor_point
                    vector_norm = np.array([vector[1], -vector[0]])
                    for test_row, test_col in (
                        anchor_point + vector_norm,
                        other_point + vector_norm,
                    ):
                        if test_col not in trees.get(test_row, set()):
                            break
                    else:  # no break; both test points are trees
                        count += 1
    return count


def main():
    input_str = load_input(DAY).strip()
    trees: dict[int, set[int]] = defaultdict(set)
    for row_top, line in enumerate(input_str.splitlines()):
        for col, c in enumerate(line):
            if c == TREE:
                trees[row_top].add(col)
    trees = dict(trees)  # un-default the dict
    answer1 = _part1(trees)
    print(f"{answer1 = }")
    answer2 = _part2(trees)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

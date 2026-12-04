from utils import load_input

DAY = 4

UNKNOWN = "?"


def _get_min_instructions(code: str) -> int:
    unique_chars = set(code)
    unique_chars.discard(UNKNOWN)
    n_unique = len(unique_chars)
    if n_unique <= 1:
        return 1
    n = len(code)
    for count in range(n_unique, n):
        for offset in range(count):
            select_chars = set(code[offset::count])
            select_chars.discard(UNKNOWN)
            if len(select_chars) > 1:  # Doesn't work
                break
        else:  # Never found an issue
            return count
    # No repeating pattern; just print the whole thing
    return n


def main():
    input_str = load_input(DAY).strip()

    answer1 = 0
    for code in input_str.splitlines():
        answer1 += _get_min_instructions(code)
    print(f"{answer1 = }")

    code_full = input_str.replace("\n", "")
    answer2 = _get_min_instructions(code_full)
    print(f"{answer2 = }")


if __name__ == "__main__":
    main()

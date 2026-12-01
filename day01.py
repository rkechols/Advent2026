from collections import Counter

from utils import load_input, product

DAY = 1
TOP_N = 3


def main():
    input_str = load_input(DAY).strip()
    ids = list(map(int, input_str.splitlines()))
    id_counts = Counter(ids)
    top_ids = id_counts.most_common(TOP_N)
    top_ids_multiplied = product(id_ for id_, _ in top_ids)
    print(f"{top_ids_multiplied = }")


if __name__ == "__main__":
    main()

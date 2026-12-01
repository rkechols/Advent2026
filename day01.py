from collections import Counter

from utils import load_input, product

DAY = 1
N = 3


def main():
    input_str = load_input(DAY).strip()
    ids = list(map(int, input_str.splitlines()))
    id_counts = Counter(ids)
    top_ids = id_counts.most_common(N)
    top_ids_multiplied = product(id_ for id_, _ in top_ids)
    print(f"{top_ids_multiplied = }")
    bottom_ids = sorted(id_counts.items(), key=lambda pair: pair[1])[:N]
    bottom_ids_multiplied = product(id_ for id_, _ in bottom_ids)
    print(f"{bottom_ids_multiplied = }")


if __name__ == "__main__":
    main()

from utils import load_input

DAY = 2
CYCLE = "roygbv"
COLOR_TO_INDEX = {c: i for i, c in enumerate(CYCLE)}
N = len(CYCLE)


def main():
    input_str = load_input(DAY).strip()
    index = 0
    for c in input_str:
        index_target = COLOR_TO_INDEX[c]
        diff = index_target - (index % N)
        if diff <= 0:  # wrap-around
            diff += N
        index += diff
    print(index)


if __name__ == "__main__":
    main()

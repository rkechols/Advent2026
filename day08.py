from utils import load_input

DAY = 8


def main():
    input_str = load_input(DAY).strip()
    seed_line, password_start_line, password_length_line = input_str.splitlines()
    seed = seed_line.split(":", maxsplit=1)[1].strip()
    password_start = int(password_start_line.split(":", maxsplit=1)[1].strip()) - 1  # Convert to 0-indexed
    password_length = int(password_length_line.split(":", maxsplit=1)[1].strip())

    password_end = password_start + password_length

    s = list(seed)
    for i in range(1, password_end):  # Top is higher than needed, but that's ok
        if len(s) >= password_end:
            break
        s.extend(reversed(s[i - 1 : 2 * i - 1]))

    print("".join(s[password_start:password_end]))


if __name__ == "__main__":
    main()

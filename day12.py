import re
from functools import cache

import numpy as np

from utils import load_input

DAY = 12

WALL = "#"
EMPTY = "."

START_ROOM = "T"
N_RECURSIVE_EXPANSIONS = 8

type Location = tuple[int, int]
type Direction = tuple[int, int]

UP: Direction = (-1, 0)
DOWN: Direction = (1, 0)
LEFT: Direction = (0, -1)
RIGHT: Direction = (0, 1)

ALL_DIRECTIONS: set[Direction] = {UP, DOWN, LEFT, RIGHT}

INF = float("inf")


def _shift(location: Location, direction: Direction) -> Location:
    return location[0] + direction[0], location[1] + direction[1]


def _inverse(direction: Direction) -> Direction:
    return direction[0] * -1, direction[1] * -1


def _in_bounds(arr: np.ndarray, location: Location) -> bool:
    return all(
        0 <= coordinate < arr_dim
        for arr_dim, coordinate in zip(arr.shape, location, strict=True)
    )  # fmt: skip


class Room:
    def __init__(self, room_chunk: str):
        super().__init__()
        name_line, recursive_str, mundane_str = room_chunk.strip().split("\n\n")
        match = re.fullmatch(r"Room \"(.)\":", name_line)
        if match is None:
            raise RuntimeError(f"Error parsing room name from line: {name_line!r}")
        self.name = match.group(1)
        self.recursive = np.array([list(line) for line in recursive_str.strip().splitlines()])
        if set(mundane_str.replace("\n", "")) != {WALL, EMPTY}:
            raise RuntimeError(f"Mundane definition for room {self.name} included char(s) other than WALL and EMPTY")
        self.mundane = np.array([list(line) for line in mundane_str.strip().splitlines()])


def main():
    input_str = load_input(DAY).strip()
    room_chunks = input_str.split("\n\n\n")
    rooms_list = [Room(room_chunk) for room_chunk in room_chunks]
    rooms = {room.name: room for room in rooms_list}

    # Validation and derived values
    unique_room_shapes = {room.recursive.shape for room in rooms_list} | {room.mundane.shape for room in rooms_list}
    if len(unique_room_shapes) != 1:
        raise ValueError("All room definitions must give the same shape")
    n_rows, n_cols = next(iter(unique_room_shapes))
    if n_rows != n_cols:
        raise ValueError("The shape of the rooms must be square")
    room_size = int(n_rows)
    room_edge_midpoint = room_size // 2

    @cache
    def doorway_for_direction(direction: Direction) -> Location:
        if direction == UP:
            row = 0
        elif direction == DOWN:
            row = room_size - 1
        else:  # LEFT or RIGHT
            row = room_edge_midpoint
        if direction == LEFT:
            col = 0
        elif direction == RIGHT:
            col = room_size - 1
        else:
            col = room_edge_midpoint
        return row, col

    cache_mundane: dict[tuple[str, Direction, Direction], int | None] = {}

    def fastest_path_across_mundane(room_name: str, from_: Direction, to: Direction) -> int | None:
        try:
            return cache_mundane[(room_name, from_, to)]
        except KeyError:
            pass
        room = rooms[room_name].mundane
        start = doorway_for_direction(from_)
        end = doorway_for_direction(to)
        to_check = {start}
        visited = set[Location]()
        n_steps = 0
        while to_check:
            to_check_next = set[Location]()
            for here in to_check:
                visited.add(here)
                for direction in ALL_DIRECTIONS:
                    neighbor = _shift(here, direction)
                    if neighbor == end:
                        value = n_steps + 1
                        cache_mundane[(room_name, from_, to)] = value
                        cache_mundane[(room_name, to, from_)] = value
                        return value
                    if neighbor in visited or not _in_bounds(room, neighbor):
                        continue
                    if room[neighbor] == EMPTY:
                        to_check_next.add(neighbor)
            n_steps += 1
            to_check = to_check_next
        cache_mundane[(room_name, from_, to)] = None
        cache_mundane[(room_name, to, from_)] = None
        return None

    @cache
    def edge_locations_of_direction(direction: Direction) -> set[Location]:
        if direction == UP:
            return {(0, i) for i in range(room_size)}
        elif direction == DOWN:
            return {(room_size - 1, i) for i in range(room_size)}
        elif direction == LEFT:
            return {(i, 0) for i in range(room_size)}
        else:  # RIGHT
            return {(i, room_size - 1) for i in range(room_size)}

    cache_recursive: dict[tuple[str, Direction, Direction, int], int | None] = {}

    def fastest_path_across_recursive(room_name: str, from_: Direction, to: Direction, level: int) -> int | None:
        try:
            return cache_recursive[(room_name, from_, to, level)]
        except KeyError:
            pass
        room = rooms[room_name].recursive
        starts = edge_locations_of_direction(from_)
        ends = edge_locations_of_direction(to)

        # Dijkstra's Algorithm

        remaining: set[tuple[Location, Direction]] = {
            ((i, j), direction)
            for i in range(room_size)
            for j in range(room_size)
            for direction in ALL_DIRECTIONS
        }  # fmt: skip
        distances: dict[tuple[Location, Direction], int] = {
            (start, from_): 0
            for start in starts
        }  # fmt: skip

        while True:
            # Check if we've visited every reachable node
            if all(distances.get(where) is None for where in remaining):
                # Return the best distance
                smallest = min(distances.get((end, to), INF) for end in ends)
                if isinstance(smallest, int):
                    value = smallest
                else:  # INF: no path exists at all
                    value = None
                cache_recursive[(room_name, from_, to, level)] = value
                cache_recursive[(room_name, to, from_, level)] = value
                return value
            # Pull the next remaining (not-yet-visited) node with the smallest distance so far
            here = min(remaining, key=lambda where: distances.get(where, INF))
            distance_to_here = distances[here]
            here_location, here_side = here
            here_room_name: str = room[here_location]

            # Check the 1 neighbor that is the adjacent side of a different room
            if _in_bounds(room, neighbor_location := _shift(here_location, here_side)):
                neighbor_side = _inverse(here_side)
                neighbor = neighbor_location, neighbor_side
                if neighbor in remaining:  # Not yet visited this neighbor
                    new_distance = distance_to_here + 1
                    if new_distance < distances.get(neighbor, INF):
                        distances[neighbor] = new_distance

            # Check the 3 neighbors that are the other 3 sides of this room
            for neighbor_side in ALL_DIRECTIONS:
                if neighbor_side == here_side:
                    continue
                neighbor = here_location, neighbor_side
                if neighbor not in remaining:  # Already visited this node
                    continue
                if (level_deeper := level + 1) <= N_RECURSIVE_EXPANSIONS:
                    step_distance = fastest_path_across_recursive(
                        here_room_name,
                        here_side,
                        neighbor_side,
                        level_deeper,
                    )
                else:
                    step_distance = fastest_path_across_mundane(here_room_name, here_side, neighbor_side)
                if step_distance is None:  # This room cannot be crossed in that way
                    continue
                new_distance = distance_to_here + step_distance
                if new_distance < distances.get(neighbor, INF):
                    distances[neighbor] = new_distance

            remaining.remove(here)

    answer = fastest_path_across_recursive(START_ROOM, LEFT, RIGHT, 0)
    print(f"{answer = }")


if __name__ == "__main__":
    main()

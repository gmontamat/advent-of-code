#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def distance(instructions: str) -> int:
    # A more elegant (memory efficient) approach
    waypoints = "roygbv"
    length = len(waypoints)
    position = 0
    distance = 0
    for i in instructions:
        position = (position + 1) % length
        distance += 1
        while True:
            if waypoints[position] == i:
                break
            else:
                position = (position + 1) % length
                distance += 1
    return distance


def main(instructions: str) -> int:
    # sort with priority rvbgyo
    alphabetic_map = {"r": "1", "v": "2", "b": "3", "g": "4", "y": "5", "o": "6"}
    rearranged = "".join([alphabetic_map[i] for i in instructions])
    rearranged = "".join(sorted(rearranged))
    reverse_map = {"1": "r", "2": "v", "3": "b", "4": "g", "5": "y", "6": "o"}
    rearranged = "".join([reverse_map[i] for i in rearranged])
    d = distance(rearranged)
    # O(1) = 6 * (len(instructions) - 1) + V_min
    # where V = 6 for r, 5 for v, ..., 1 for o
    if 'o' in instructions:
        assert d == 6 * (len(instructions) - 1) + 1
    elif 'y' in instructions:
        assert d == 6 * (len(instructions) - 1) + 2
    elif 'g' in instructions:
        assert d == 6 * (len(instructions) - 1) + 3
    elif 'b' in instructions:
        assert d == 6 * (len(instructions) - 1) + 4
    elif 'v' in instructions:
        assert d == 6 * (len(instructions) - 1) + 5
    else:
        assert d == 6 * (len(instructions) - 1) + 6
    return d


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        for line in fin:
            instructions = line.strip()
            print(main(instructions))

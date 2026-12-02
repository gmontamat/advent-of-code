#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def distance(instructions: str) -> int:
    waypoints = "roygbv" * 100000
    position = 0
    for i in instructions:
        position += 1
        while True:
            if waypoints[position] == i:
                break
            else:
                position += 1
    return position


def main(instructions: str) -> int:
    # sort with priority rvbgyo
    alphabetic_map = {"r": "1", "v": "2", "b": "3", "g": "4", "y": "5", "o": "6"}
    rearranged = "".join([alphabetic_map[i] for i in instructions])
    rearranged = "".join(sorted(rearranged))
    reverse_map = {"1": "r", "2": "v", "3": "b", "4": "g", "5": "y", "6": "o"}
    rearranged = "".join([reverse_map[i] for i in rearranged])
    return distance(rearranged)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        for line in fin:
            instructions = line.strip()
            print(main(instructions))

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(instructions: str) -> int:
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


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        for line in fin:
            instructions = line.strip()
            print(main(instructions))

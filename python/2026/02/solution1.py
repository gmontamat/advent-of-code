#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(instructions: str) -> int:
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


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        for line in fin:
            instructions = line.strip()
            print(main(instructions))

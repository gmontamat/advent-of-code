#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(forest: list[list[str]]) -> int:
    # Advent of convolutions!
    size = len(forest)
    squares = 0
    for kernel_size in range(2, size + 1):
        for row in range(size - kernel_size + 1):
            for col in range(size - kernel_size + 1):
                # print(row, col, kernel_size)
                if (forest[row][col] == "#" and
                    forest[row][col + kernel_size - 1] == "#" and
                    forest[row + kernel_size - 1][col] == "#" and
                    forest[row + kernel_size - 1][col + kernel_size - 1] == "#"):
                        squares += 1
    return squares


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    _map = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            if not row:
                print(main(_map))
                _map = []
            else:
                _map.append([t for t in row])
    print(main(_map))

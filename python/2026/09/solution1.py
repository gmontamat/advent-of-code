#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(grid: list[list[str]]) -> int:
    size = len(grid)
    options = {
        (row, col): {"|", "-", "F", "7", "L", "J"}  # more than 1 item implies "."
        for row in range(size)
        for col in range(size)
    }
    # Complete known ones
    for row in range(size):
        for col in range(size):
            if grid[row][col] != ".":
                options[(row, col)] = {grid[row][col]}  # completes "#"
    # Solve
    no_up = {"|", "L", "J"}
    no_down = {"|", "7", "F"}
    no_left = {"-", "7", "J"}
    no_right = {"-", "F", "L"}
    changes = True
    while changes:
        changes = False
        for row in range(size):
            for col in range(size):
                if len(options[(row, col)]) == 1:
                    # solved trace
                    continue
                # attempt to solve
                possibilities = options[(row, col)].copy()
                if row == 0:
                    possibilities -= no_up
                elif row == size - 1:
                    possibilities -= no_down
                if col == 0:
                    possibilities -= no_left
                elif col == size - 1:
                    possibilities -= no_right
                if row > 0 and not (options[(row - 1, col)] & no_down):
                    possibilities -= no_up
                if row < size - 1 and not (options[(row + 1, col)] & no_up):
                    possibilities -= no_down
                if col > 0 and not (options[(row, col - 1)] & no_right):
                    possibilities -= no_left
                if col < size - 1 and not (options[(row, col + 1)] & no_left):
                    possibilities -= no_right
                # vertical middle sandwich
                if row > 0 and row < size - 1:
                    if len(options[(row - 1, col)] | no_down) == 3 and len(options[(row + 1, col)] | no_up) == 3:
                        possibilities = {"|"}
                # horizontal middle sandwich
                if col > 0 and col < size - 1:
                    if len(options[(row, col - 1)] | no_right) == 3 and len(options[(row, col + 1)] | no_left) == 3:
                        possibilities = {"-"}
                # 7 is found
                if col > 0 and row < size - 1:
                    if len(options[(row, col - 1)] | no_right) == 3 and len(options[(row + 1, col)] | no_up) == 3:
                        possibilities = {"7"}
                # F is found
                if col < size - 1 and row < size - 1:
                    if len(options[(row, col + 1)] | no_left) == 3 and len(options[(row + 1, col)] | no_up) == 3:
                        possibilities = {"F"}
                # L is found
                if col < size - 1 and row > 0:
                    if len(options[(row, col + 1)] | no_left) == 3 and len(options[(row - 1, col)] | no_down) == 3:
                        possibilities = {"L"}
                # J is found
                if col > 0 and row > 0:
                    if len(options[(row, col - 1)] | no_right) == 3 and len(options[(row - 1, col)] | no_down) == 3:
                        possibilities = {"J"}
                # Have we found something
                if len(possibilities) < len(options[(row, col)]):
                    changes = True
                    options[(row, col)] = possibilities
    # check print time
    base = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    row_factor = 0
    for row in range(size):
        col_factor = 0
        for col in range(size):
            if len(options[(row, col)]) > 1:
                # print(".", end="")
                pass
            else:
                trace = next(iter(options[(row, col)]))
                # print(trace, end="")
                if trace != "#":
                    total += (1 + row_factor + col_factor) * base[trace]
            col_factor += 1000
        # print()
        row_factor += 1
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    grid = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            grid.append([trace for trace in row])
    print(main(grid))

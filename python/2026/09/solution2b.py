#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from typing import Optional
from copy import deepcopy


sys.setrecursionlimit(10000)

def board(options, size) -> str:
    view = "\n"
    for row in range(size):
        for col in range(size):
            if len(options[(row, col)]) > 1:
                view += "."
            else:
                trace = next(iter(options[(row, col)]))
                view += trace
        view += "\n"
    return view


def get_print_time(options, size) -> int:
    base = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    row_factor = 0
    for row in range(size):
        col_factor = 0
        for col in range(size):
            if len(options[(row, col)]) > 1:
                pass
            else:
                trace = next(iter(options[(row, col)]))
                if trace != "#":
                    total += (1 + row_factor + col_factor) * base[trace]
            col_factor += 1000
        row_factor += 1
    return total


def dfs(current, prev, total, visited, options):
    if current in visited:
        if len(visited) < total:
            return None
        else:
            return options
    visited.add(current)
    no_up    = {"|", "L", "J"}
    no_down  = {"|", "7", "F"}
    no_left  = {"-", "7", "J"}
    no_right = {"-", "F", "L"}
    r, c = current
    traces = list(options[current])
    saved = options[current].copy()
    for option in traces:
        result = None
        options[current] = {option}
        if option == "F":
            # ports: down (r+1,c) and right (r,c+1)
            if prev == (r + 1, c):
                if options[(r, c + 1)] & no_left:
                    result = dfs((r, c + 1), current, total, visited.copy(), options)
            elif prev == (r, c + 1):
                if options[(r + 1, c)] & no_up:
                    result = dfs((r + 1, c), current, total, visited.copy(), options)
        elif option == "7":
            # ports: down (r+1,c) and left (r,c-1)
            if prev == (r + 1, c):
                if options[(r, c - 1)] & no_right:
                    result = dfs((r, c - 1), current, total, visited.copy(), options)
            elif prev == (r, c - 1):
                if options[(r + 1, c)] & no_up:
                    result = dfs((r + 1, c), current, total, visited.copy(), options)
        elif option == "L":
            # ports: up (r-1,c) and right (r,c+1)
            if prev == (r - 1, c):
                if options[(r, c + 1)] & no_left:
                    result = dfs((r, c + 1), current, total, visited.copy(), options)
            elif prev == (r, c + 1):
                if options[(r - 1, c)] & no_down:
                    result = dfs((r - 1, c), current, total, visited.copy(), options)
        elif option == "J":
            # ports: up (r-1,c) and left (r,c-1)
            if prev == (r - 1, c):
                if options[(r, c - 1)] & no_right:
                    result = dfs((r, c - 1), current, total, visited.copy(), options)
            elif prev == (r, c - 1):
                if options[(r - 1, c)] & no_down:
                    result = dfs((r - 1, c), current, total, visited.copy(), options)
        elif option == "|":
            # ports: up (r-1,c) and down (r+1,c)
            if prev == (r - 1, c):
                if options[(r + 1, c)] & no_up:
                    result = dfs((r + 1, c), current, total, visited.copy(), options)
            elif prev == (r + 1, c):
                if options[(r - 1, c)] & no_down:
                    result = dfs((r - 1, c), current, total, visited.copy(), options)
        else:
            assert option == "-"
            # ports: left (r,c-1) and right (r,c+1)
            if prev == (r, c - 1):
                if options[(r, c + 1)] & no_left:
                    result = dfs((r, c + 1), current, total, visited.copy(), options)
            elif prev == (r, c + 1):
                if options[(r, c - 1)] & no_right:
                    result = dfs((r, c - 1), current, total, visited.copy(), options)
        if result is not None:
            return result
    options[current] = saved
    visited.discard(current)
    return None


def dfsbad(current, prev, total, visited, options):
    if current in visited:
        if len(visited) < total:
            return None
        else:
            return options
    visited.add(current)
    no_up = {"|", "L", "J"}
    no_down = {"|", "7", "F"}
    no_left = {"-", "7", "J"}
    no_right = {"-", "F", "L"}
    # Recursion
    traces = list(options[current])
    saved = options[current].copy()
    for option in traces:
        result = None
        if option == "F":
            options[current] = {"F"}
            if prev[1] > current[1]:
                if options[(current[0] + 1, current[1])] & no_up:
                    result = dfs((current[0] + 1, current[1]), current, total, visited.copy(), options)
            else:
                if options[(current[0], current[1] + 1)] & no_left:
                    result = dfs((current[0], current[1] + 1), current, total, visited.copy(), options)
            if result is not None:
                return result
        elif option == "7":
            options[current] = {"7"}
            if prev[1] < current[1]:
                if options[(current[0] + 1, current[1])] & no_up:
                    result = dfs((current[0] + 1, current[1]), current, total, visited.copy(), options)
            else:
                assert prev[0] > current[0]
                if options[(current[0], current[1] - 1)] & no_right:
                    result = dfs((current[0], current[1] - 1), current, total, visited.copy(), options)
            if result is not None:
                return result
        elif option == "L":
            options[current] = {"L"}
            if prev[0] < current[0]:
                if options[(current[0], current[1] + 1)] & no_left:
                    result = dfs((current[0], current[1] + 1), current, total, visited.copy(), options)
            else:
                if options[(current[0] - 1, current[1])] & no_down:
                    result = dfs((current[0] - 1, current[1]), current, total, visited.copy(), options)
            if result is not None:
                return result
        elif option == "J":
            options[current] = {"J"}
            if prev[0] < current[0]:
                if options[(current[0], current[1] - 1)] & no_right:
                    result = dfs((current[0], current[1] - 1), current, total, visited.copy(), options)
            else:
                if options[(current[0] - 1, current[1])] & no_down:
                    result = dfs((current[0] - 1, current[1]), current, total, visited.copy(), options)
            if result is not None:
                return result
        elif option == "|":
            options[current] = {"|"}
            if prev[0] < current[0]:
                if options[(current[0] + 1, current[1])] & no_up:
                    result = dfs((current[0] + 1, current[1]), current, total, visited.copy(), options)
            else:
                if options[(current[0] - 1, current[1])] & no_down:
                    result = dfs((current[0] - 1, current[1]), current, total, visited.copy(), options)
            if result is not None:
                return result
        else:
            assert option == "-"
            options[current] = {"-"}
            if prev[1] < current[1]:
                if options[(current[0], current[1] + 1)] & no_left:
                    result = dfs((current[0], current[1] + 1), current, total, visited.copy(), options)
            else:
                if options[(current[0], current[1] - 1)] & no_right:
                    result = dfs((current[0], current[1] - 1), current, total, visited.copy(), options)
            if result is not None:
                return result
    options[current] = saved
    visited.discard(current)
    return None


def solve(
    options: Optional[dict[tuple[int, int],
    set[str]]], size: int
) -> Optional[dict[tuple[int, int], set[str]]]:
    if options is None:
        return None  # unfeasible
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
                if row == 0 or len(options[(row-1, col)] | {"#", "-", "L", "J"}) == 4:
                    possibilities -= no_up
                if row == size - 1 or len(options[(row+1, col)] | {"#", "-", "7", "F"}) == 4:
                    possibilities -= no_down
                if col == 0 or len(options[(row, col-1)] | {"#", "|", "J", "7"}) == 4:
                    possibilities -= no_left
                if col == size - 1 or len(options[(row, col+1)] | {"#", "|", "L", "F"}) == 4:
                    possibilities -= no_right
                if row > 0 and not (options[(row - 1, col)] & no_down):
                    possibilities -= no_up
                if row < size - 1 and not (options[(row + 1, col)] & no_up):
                    possibilities -= no_down
                if col > 0 and not (options[(row, col - 1)] & no_right):
                    possibilities -= no_left
                if col < size - 1 and not (options[(row, col + 1)] & no_left):
                    possibilities -= no_right
                # check if can only connect upwards
                if row > 0 and len(options[(row-1, col)] | no_down) == 3:
                    possibilities &= no_up
                # check if can only connect downwards
                if row < size - 1 and len(options[(row+1, col)] | no_up) == 3:
                    possibilities &= no_down
                # check if can only connect upwards
                if col > 0 and len(options[(row, col-1)] | no_right) == 3:
                    possibilities &= no_left
                # check if can only connect upwards
                if col < size - 1 and len(options[(row, col+1)] | no_left) == 3:
                    possibilities &= no_right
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
    obstructions = 0
    for row in range(size):
        for col in range(size):
            if next(iter(options[(row, col)])) == "#":
                obstructions += 1
    return dfs((0, 0), (0, 1), size * size - obstructions, set(), options)


def main(grid: list[list[str]]) -> int:
    # advent of sudoku-like constraint solver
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
    options = solve(options, size)
    # Get print time
    base = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    row_factor = 0
    for row in range(size):
        col_factor = 0
        for col in range(size):
            if len(options[(row, col)]) > 1:
                #print(".", end="")
                pass
            else:
                trace = next(iter(options[(row, col)]))
                #print(trace, end="")
                if trace != "#":
                    total += (1 + row_factor + col_factor) * base[trace]
            col_factor += 1000
        #print()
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

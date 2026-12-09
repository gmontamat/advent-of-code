#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from typing import Optional
from copy import deepcopy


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


def is_solved(options, size) -> bool:
    for row in range(size):
        for col in range(size):
            if len(options[(row, col)]) != 1:
                return False
    return True


def has_inner_loop(options, size):
    """
    Check if solved cells form a premature closed loop.
    Returns True if there's a loop that doesn't include all required cells.
    """
    # Find a solved non-obstruction cell to start from
    start = None
    total_required = 0
    for row in range(size):
        for col in range(size):
            cell_options = options[(row, col)]
            if len(cell_options) == 1:
                trace = next(iter(cell_options))
                if trace != "#":
                    total_required += 1
                    if start is None:
                        start = (row, col)
            else:
                # Unsolved cells still count as required
                total_required += 1
    
    if start is None:
        return False
    
    # Trace the path from start, following only solved cells
    connects_up = {"|", "L", "J"}
    connects_down = {"|", "7", "F"}
    connects_left = {"-", "7", "J"}
    connects_right = {"-", "F", "L"}
    
    cell = start
    direction = None  # Figure out initial direction
    
    # Determine initial direction based on start cell's trace
    trace = next(iter(options[start]))
    if trace in connects_right:
        direction = 2  # right
    elif trace in connects_down:
        direction = 1  # down
    elif trace in connects_left:
        direction = 0  # left
    else:
        direction = 3  # up
    
    visited_solved = 0
    hit_unsolved = False
    
    while True:
        trace = next(iter(options[cell]))
        visited_solved += 1
        
        # Determine next cell and direction
        if trace == "F":
            if direction == 0:
                cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3:
                cell, direction = (cell[0], cell[1] + 1), 2
            else:
                return False  # Invalid path
        elif trace == "7":
            if direction == 2:
                cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3:
                cell, direction = (cell[0], cell[1] - 1), 0
            else:
                return False
        elif trace == "J":
            if direction == 2:
                cell, direction = (cell[0] - 1, cell[1]), 3
            elif direction == 1:
                cell, direction = (cell[0], cell[1] - 1), 0
            else:
                return False
        elif trace == "L":
            if direction == 0:
                cell, direction = (cell[0] - 1, cell[1]), 3
            elif direction == 1:
                cell, direction = (cell[0], cell[1] + 1), 2
            else:
                return False
        elif trace == "-":
            if direction == 2:
                cell, direction = (cell[0], cell[1] + 1), 2
            elif direction == 0:
                cell, direction = (cell[0], cell[1] - 1), 0
            else:
                return False
        elif trace == "|":
            if direction == 1:
                cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3:
                cell, direction = (cell[0] - 1, cell[1]), 3
            else:
                return False
        
        # Check bounds
        if cell[0] < 0 or cell[0] >= size or cell[1] < 0 or cell[1] >= size:
            return False
        
        # Check if next cell is unsolved
        if len(options[cell]) > 1:
            hit_unsolved = True
            break
        
        # Check if we're back at start
        if cell == start:
            break
    
    # If we completed a loop without hitting unsolved cells,
    # and didn't visit all required cells, it's a premature inner loop
    if not hit_unsolved and visited_solved < total_required:
        return True
    
    return False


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
                    if len(possibilities) == 0:  # Fail immediately!
                        return None
                    options[(row, col)] = possibilities
    # Check if solved
    minimum_cell = (None, None)
    minimum_options = 9
    best_degree = 0
    solved = True
    for row in range(size):
        for col in range(size):
            n = len(options[(row, col)])
            if n == 0:
                return None
            elif n > 1:
                solved = False
                if n < minimum_options:
                    minimum_options = n
                    minimum_cell = (row, col)
                if n == minimum_options:
                    unsolved_neighbors = sum(
                        1 for nr, nc in [(row-1,col), (row+1,col), (row,col-1), (row,col+1)]
                        if 0 <= nr < size and 0 <= nc < size and len(options[(nr,nc)]) > 1
                    )
                    if unsolved_neighbors > best_degree:
                        minimum_cell = (row, col)
                        best_degree = unsolved_neighbors
    if solved:
        # is it a single connected circuit?
        # count "#"s
        obstructions = 0
        for row in range(size):
            for col in range(size):
                if next(iter(options[(row, col)])) == "#":
                    obstructions += 1
        cell = (0, 0)
        visited = 0
        direction = 0  # 0: left, 1: down, 2: right, 3: up
        while cell != (0, 0) or visited == 0:
            visited += 1
            trace = next(iter(options[cell]))
            if trace == "F":
                if direction == 0:
                    cell = (cell[0] + 1, cell[1])
                    direction = 1
                else:
                    if direction == 3:
                        cell = (cell[0], cell[1] + 1)
                        direction = 2
                    else:
                        return None
            elif trace == "7":
                if direction == 2:
                    cell = (cell[0] + 1, cell[1])
                    direction = 1
                else:
                    if direction == 3:
                        cell = (cell[0], cell[1] - 1)
                        direction = 0
                    else:
                        return None
            elif trace == "J":
                if direction == 2:
                    cell = (cell[0] - 1, cell[1])
                    direction = 3
                else:
                    if direction == 1:
                        cell = (cell[0], cell[1] - 1)
                        direction = 0
                    else:
                        return None
            elif trace == "L":
                if direction == 0:
                    cell = (cell[0] - 1, cell[1])
                    direction = 3
                else:
                    if direction == 1:
                        cell = (cell[0], cell[1] + 1)
                        direction = 2
                    else:
                        return None
            elif trace == "-":
                if direction == 2:
                    cell = (cell[0], cell[1] + 1)
                    direction = 2
                else:
                    if direction == 0:
                        cell = (cell[0], cell[1] - 1)
                        direction = 0
                    else:
                        return None
            else:
                assert trace == "|"
                if direction == 1:
                    cell = (cell[0] + 1, cell[1])
                    direction = 1
                else:
                    if direction == 3:
                        cell = (cell[0] - 1, cell[1])
                        direction = 3
                    else:
                        return None
        if visited == size * size - obstructions:
            #print(board(options, size))
            #print(get_print_time(options, size))
            #print()
            return options
        else:
            #print("foo")
            return None
    # if has_inner_loop(options, size):
    #     return None
    # Recurse (use almost solved cell)
    for trace in list(options[minimum_cell]):
        candidate = deepcopy(options)
        candidate[minimum_cell] = {trace}
        result = solve(candidate, size)
        if result is not None:
            return result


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

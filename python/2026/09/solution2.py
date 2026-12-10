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


# connect-sets: traces that have a port facing that direction
CONNECT_UP    = {"|", "L", "J"}
CONNECT_DOWN  = {"|", "7", "F"}
CONNECT_LEFT  = {"-", "7", "J"}
CONNECT_RIGHT = {"-", "F", "L"}

# side of X -> (delta to that neighbor, set of traces the NEIGHBOR needs to face X)
SIDES = {
    "up":    ((-1, 0), CONNECT_DOWN),
    "down":  (( 1, 0), CONNECT_UP),
    "left":  ((0, -1), CONNECT_RIGHT),
    "right": ((0,  1), CONNECT_LEFT),
}
# set of traces X needs to have a port toward that side
PORT = {"up": CONNECT_UP, "down": CONNECT_DOWN, "left": CONNECT_LEFT, "right": CONNECT_RIGHT}
OPPOSITE  = {"up": "down", "down": "up", "left": "right", "right": "left"}
# direction of travel when walking from X into the neighbor on that side
ENTRY_DIR = {"up": 3, "down": 1, "left": 0, "right": 2}  # 0:left 1:down 2:right 3:up


def follow_open_path(options, size, cell, direction):
    seen = {cell}
    while True:
        trace = next(iter(options[cell]))
        if trace == "F":
            if direction == 0:   cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3: cell, direction = (cell[0], cell[1] + 1), 2
            else: return None
        elif trace == "7":
            if direction == 2:   cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3: cell, direction = (cell[0], cell[1] - 1), 0
            else: return None
        elif trace == "J":
            if direction == 2:   cell, direction = (cell[0] - 1, cell[1]), 3
            elif direction == 1: cell, direction = (cell[0], cell[1] - 1), 0
            else: return None
        elif trace == "L":
            if direction == 0:   cell, direction = (cell[0] - 1, cell[1]), 3
            elif direction == 1: cell, direction = (cell[0], cell[1] + 1), 2
            else: return None
        elif trace == "-":
            if direction == 2:   cell, direction = (cell[0], cell[1] + 1), 2
            elif direction == 0: cell, direction = (cell[0], cell[1] - 1), 0
            else: return None
        else:
            assert trace == "|"
            if direction == 1:   cell, direction = (cell[0] + 1, cell[1]), 1
            elif direction == 3: cell, direction = (cell[0] - 1, cell[1]), 3
            else: return None
        if not (0 <= cell[0] < size and 0 <= cell[1] < size):
            return None
        if cell in seen:  # closed a loop of solved cells
            return None
        seen.add(cell)
        if options[cell] == {"#"}:
            return None
        if len(options[cell]) > 1:
            return cell  # reached a free cell


def classify_neighbors(options, size, row, col):
    """
    Split  neighbors into open (trace faces X),
    wall (#/edge/wrong-direction),
    and free (unsolved) sides.
    """
    open_sides, wall_sides, free_sides = [], [], []
    for side in ("up", "down", "left", "right"):
        (dr, dc), faces_x = SIDES[side]
        nr, nc = row + dr, col + dc
        if not (0 <= nr < size and 0 <= nc < size):
            wall_sides.append(side)
            continue
        cell_opts = options[(nr, nc)]
        if len(cell_opts) > 1:
            free_sides.append((side, nr, nc))
            continue
        trace = next(iter(cell_opts))
        if trace == "#" or trace not in faces_x:
            wall_sides.append(side)
        else:
            open_sides.append((side, nr, nc))
    return open_sides, wall_sides, free_sides


def apply_path_rule(options, size):
    """
    If an unsolved cell X has exactly 1 open neighbor, 1 wall neighbor and
    2 free neighbors: X must enter from the open neighbor and exit through
    one of the free ones. Follow the open neighbor until it reaches a free
    cell; if that cell is one of the free X neighbors, pretend it's a wall:
    X is forced through the other free neighbor to avoid an inner loop.
    """
    narrowed = False
    for row in range(size):
        for col in range(size):
            if len(options[(row, col)]) <= 1:
                continue
            open_sides, wall_sides, free_sides = classify_neighbors(options, size, row, col)
            if not (len(open_sides) == 1 and len(wall_sides) == 1 and len(free_sides) == 2):
                continue
            a_side, ar, ac = open_sides[0]
            reached = follow_open_path(options, size, (ar, ac), ENTRY_DIR[a_side])
            if reached is None:
                continue
            f_side = next((s for s, fr, fc in free_sides if (fr, fc) == reached), None)
            if f_side is None:
                continue  # reached free cell isn't adjacent to X: no info
            other_side = next(s for s, _, _ in free_sides if s != f_side)
            # X: port toward the open neighbor + port toward the other free cell,
            #    never a port toward the reached cell
            new_opts = (options[(row, col)] & PORT[a_side] & PORT[other_side]) - PORT[f_side]
            if len(new_opts) < len(options[(row, col)]):
                if not new_opts:
                    return False, True
                options[(row, col)] = new_opts
                narrowed = True
            # reached free cell: can't connect back toward X either (symmetric)
            f_opts = options[reached] - PORT[OPPOSITE[f_side]]
            if len(f_opts) < len(options[reached]):
                if not f_opts:
                    return False, True
                options[reached] = f_opts
                narrowed = True
    return narrowed, False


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
        # prune premature inner loops
        narrowed, dead = apply_path_rule(options, size)
        if dead:
            return None
        if narrowed:
            changes = True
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

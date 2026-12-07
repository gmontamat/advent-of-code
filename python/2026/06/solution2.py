#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from copy import deepcopy
from math import sqrt


def dfs(grid, step, all_corners, connections, used, solutions):
    step += 1
    if step == len(grid):
        solutions.append(deepcopy(grid))
        return
    # find corner at grid[step][step]
    prev = grid[step - 1][step - 1]
    corner = None
    for c in all_corners[step]:
        if c not in used and len(set(connections[c]) & set(connections[prev])) == 2:
            corner = c
            break
    if corner is None:
        return  # no corner fits
    # find one left and one above corner
    candidates = list((set(connections[corner]) & set(connections[prev])) - used)
    if len(candidates) != 2:
        return
    for a, b in (candidates, candidates[::-1]):
        g = deepcopy(grid)
        u = used | {corner, a, b}
        g[step][step] = corner
        g[step - 1][step] = a
        g[step][step - 1] = b
        ok = True
        i = 1
        while step - i > 0:
            i += 1
            col_cand = (set(connections[g[step - i][step - 1]]) &
                        set(connections[g[step - i + 1][step]]) - u)
            if len(col_cand) != 1:
                ok = False
                break
            col = col_cand.pop()
            g[step - i][step] = col
            u.add(col)
            row_cand = (set(connections[g[step - 1][step - i]]) &
                        set(connections[g[step][step - i + 1]]) - u)
            if len(row_cand) != 1:
                ok = False
                break
            row = row_cand.pop()
            g[step][step - i] = row
            u.add(row)
        if ok:
            dfs(g, step, all_corners, connections, u, solutions)


def dfsbad(grid, step, all_corners, connections, used, solutions):
    step += 1
    if step == len(grid):
        solutions.append(deepcopy(grid))
        return
    # fill corner at step
    for corner in all_corners[step]:
        if len(set(connections[corner]) & set(connections[grid[step-1][step-1]])) == 2:
            grid[step][step] = corner
            used.add(corner)
            break
    else:
        return
    # fill the rest
    candidates = list(
        set(connections[grid[step][step]]) &
        set(connections[grid[step-1][step-1]])
    )
    # print(candidates)
    grid[step-1][step] = candidates[0]
    grid[step][step-1] = candidates[1]
    i = 1
    valid = True
    added = set(candidates)
    while step - i > 0:
        i += 1
        col_candidate = set(connections[grid[step-i][step-1]]) & set(connections[grid[step-i+1][step]])
        if not col_candidate:
            valid = False
            break
        col = col_candidate.pop()
        grid[step-i][step] = col
        added.add(col)
        row_candidate = set(connections[grid[step-1][step-i]]) & set(connections[grid[step][step-i+1]])
        if not row_candidate:
            valid = False
            break
        row = row_candidate.pop()
        grid[step][step-i] = row
        added.add(row)
    if valid:
        dfs(grid, step, all_corners, connections, used | added, solutions)
    # backtrack
    grid[step-1][step] = candidates[1]
    grid[step][step-1] = candidates[0]
    i = 1
    valid = True
    added = set(candidates)
    while step - i > 0:
        i += 1
        col_candidate = set(connections[grid[step-i][step-1]]) & set(connections[grid[step-i+1][step]])
        if not col_candidate:
            valid = False
            break
        col = col_candidate.pop()
        grid[step-i][step] = col
        added.add(col)
        row_candidate = set(connections[grid[step-1][step-i]]) & set(connections[grid[step][step-i+1]])
        if not row_candidate:
            valid = False
            break
        row = row_candidate.pop()
        grid[step][step-i] = row
        added.add(row)
    if valid:
        dfs(grid, step, all_corners, connections, used | added, solutions)


def main(connections: dict[str, list[str]]) -> str:
    # advent of a puzzle solver!
    # complete adjacency
    for id_in, ids_out in connections.copy().items():
        for id_out in ids_out:
            if id_out not in connections:
                connections[id_out] = []
            if id_in not in connections[id_out]:
                connections[id_out].append(id_in)
    # puzzle size
    size = int(sqrt(len(connections)))
    # print(f"puzzle: {size}x{size}")
    # group pieces by type
    corner_pieces = set()
    # edge_pieces = []
    inner_pieces = set()  # example is trivial because of size there's 1 inner
    for id_in, ids_out in connections.items():
        if len(ids_out) == 2:
            corner_pieces.add(id_in)
        elif len(ids_out) == 3:
            # edge_pieces.append(id_in)
            pass
        else:
            inner_pieces.add(id_in)
    # we need to build from the center
    original_connections = deepcopy(connections)
    all_corners = []
    center = None
    while True:
        if len(corner_pieces) == 1:
            center = list(corner_pieces)[0]
            break
        all_corners.append(corner_pieces)
        assert len(corner_pieces) == 4
        new_corners = set()
        for corner in corner_pieces:
            corner_neighbors = connections[corner]
            assert len(corner_neighbors) == 2
            for piece in inner_pieces:
                if (corner_neighbors[0] in connections[piece] and
                    corner_neighbors[1] in connections[piece]):
                    new_corners.add(piece)
                    connections[piece].remove(corner_neighbors[0])  # these are edges
                    connections[piece].remove(corner_neighbors[1])
                    inner_pieces.remove(piece)
                    break
        # remove current corners
        corner_pieces = new_corners.copy()
    # now we need to actually solve the puzzle
    all_corners = all_corners + [{center}] + all_corners[::-1]
    solutions = []
    for corner in all_corners[0]:
        grid = [[0] * size for _ in range(size)]
        grid[0][0] = corner
        # 4 solutions
        dfs(grid, 0, all_corners, original_connections, {corner}, solutions)
    print(len(solutions))
    check = {
        "1": (47, 30),
        "2": (29, 59),
        # "3": (56, 35),
        # center: (size // 2, size // 2),
    }
    for solution in solutions:
        values = {}
        for row in range(size):
            for col in range(size):
                if solution[row][col] in ['1', '2', '2026']:
                    values[solution[row][col]] = (row, col)
        print(values)
        if (check["1"][0] - check["2"][0] == values["1"][0] - values["2"][0] and
            check["1"][1] - check["2"][1] == values["1"][1] - values["2"][1]):
            return values["2026"][0] - values["1"][0] + check["1"][0], values["2026"][1] - values["1"][1] + check["1"][1]
    return "nan"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    connections = {}
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            id_in, ids_out = row.split("-")
            connections[id_in] = ids_out.split(",")
    print(main(connections))

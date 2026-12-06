#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from collections import permutations
from math import sqrt


def dfs(grid, step, all_corners, checks, connections, used):
    if step == size:
        ok = True
        for _id, coord in checks.items():
            if grid[coord[0]][coord[1]] != _id:
                ok = False
                break
        return ok
    step += 1
    # fill in corner at step 
    for corner in all_corners[step]:
        if len(set(connections[corner]).union(set(connections[grid[step-1][step-1]]))) == 2:
            grid[step][step] = corner
            used.add(corner)
            break
    # fill rows



    if step == 1:
        # we have 2 possible rotations
        candidates = list(set(connections[grid[0][0]]).union(set(connections[grid[1][1]])))
        assert candidates == 2
        grid[1][0] = candidates[0]
        grid[0][1] = candidates[1]
        if dfs(grid, step, all_corners, checks, connections, used):
            return True
        # backtrack
        used = {grid[0][0], grid[1][1], candidates[0], candidates[1]}
        grid[1][0] = candidates[1]
        grid[0][1] = candidates[0]
        return dfs(grid, step, all_corners, checks, connections, used)
    else:
        candidates = list(set(connections[grid[0][0]]).union(set(connections[grid[1][1]])))

    return dfs(grid, step, all_corners, checks, connections, used)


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
    check = {
        "1": (47, 30),
        "2": (29, 59),
        "3": (56, 35),
        center: (size // 2, size // 2),
    }
    for corner in all_corners[0]:
        grid = [[0] * size] * size
        grid[0][0] = corner
        # 4 solutions
        dfs(grid, 0, all_corners, connections, {corner})
        

            for row in range(size):
                for col in range(size):
                    if grid[row][col] == "2026":
                        return f"{row},{col}"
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

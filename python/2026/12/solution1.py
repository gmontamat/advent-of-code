#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(recursive, mundane, recursions) -> int:
    # strategy: solve each map individually for
    # left -> right, left -> up, left -> down,
    # up -> right, down -> up (reversible),
    # down -> right
    print(recursive)
    print(mundane)
    left_right = {}
    left_up = {}
    left_down = {}
    up_right = {}
    up_down = {}
    down_right = {}
    for room, grid in mundane.items():
        left_right[room] = distance_lr(grid)
        left_up[room] = distance_lu(grid)
        left_down[room] = distance_ld(grid)
        up_down[room] = distance_ud(grid)
        down_right[room] = distance_dr(grid)
    # Create
    grid = recursive["T"]
    for _ in range(recursions - 1):
        # build recursion
        grid = []  # TODO
    # no need to build final mundane
    # astar with known distances
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    mundane = {}
    recursive = {}
    with open(file_path, "r") as fin:
        while True:
            line = fin.readline().strip()
            if not line:
                break
            room = line.split('"')[1]
            line = fin.readline()  # Skip empty line
            recursive_room = []
            mundane_room = []
            while True:
                row = fin.readline().strip()
                if not row:
                    break
                recursive_room.append([tile for tile in row])
            while True:
                row = fin.readline().strip()
                if not row:
                    break
                mundane_room.append([tile for tile in row])
            recursive[room] = recursive_room
            mundane[room] = mundane_room
            fin.readline()
    print(main(recursive, mundane, 1))

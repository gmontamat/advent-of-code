#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import heapq


def get_neighbors(grid, position):
    y, x = position
    neighbors = []
    for dx, dy in [(1, 0), (0, -1), (0, 1), (-1, 0)]:
        nx, ny = x + dx, y + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            if grid[ny][nx] == ".":
                neighbors.append((ny, nx))
    return neighbors


def estimate_distance(position, end):
    """Manhattan distance"""
    y, x = position
    y_end, x_end = end
    return abs(y - y_end) + abs(x - x_end)


def astar(grid, start, end):
    """Based on pseudocode from
    https://en.wikipedia.org/wiki/A*_search_algorithm
    """
    open_set = []
    heapq.heappush(open_set, (estimate_distance(start, end), start))
    f_score = {start: estimate_distance(start, end)}
    g_score = {start: 0}
    # came_from = {}
    while open_set:
        f, position = heapq.heappop(open_set)
        if position == end:
            return f
        for new_position in get_neighbors(grid, position):
            new_g = g_score[position] + 1
            if new_position not in g_score or new_g < g_score[new_position]:
                # came_from[new_position] = position
                g_score[new_position] = new_g
                f_score[new_position] = new_g + estimate_distance(new_position, end)
                if new_position not in open_set:
                    heapq.heappush(open_set, (f_score[new_position], new_position))
    return float("inf")


def get_doors(grid):
    size = len(grid)
    mid = size // 2
    return (mid, 0), (0, mid), (size - 1, mid), (mid, mid)


def get_distance(grid, start, end):
    # plus one to pass door
    return astar(grid, start, start) + 1


def main(recursive, mundane, recursions) -> int:
    # strategy: solve each map individually for
    # left -> right, left -> up, left -> down,
    # up -> right, down -> up (reversible),
    # down -> right
    # then build recursive map
    # then it's dynamic programming col by col
    # print(recursive)
    # print(mundane)
    # Solve each mundane grid individually
    left_right = {}
    left_up = {}
    left_down = {}
    up_right = {}
    up_down = {}
    down_right = {}
    for room, grid in mundane.items():
        doors = get_doors(grid)
        left_right[room] = get_distance(grid, doors[0], doors[3])
        left_up[room] = get_distance(grid, doors[0], doors[1])
        left_down[room] = get_distance(grid, doors[0], doors[2])
        up_down[room] = get_distance(grid, doors[1], doors[2])
        down_right[room] = get_distance(grid, doors[2], doors[3])
    # Create recursive map
    grid = recursive["T"]
    for _ in range(recursions - 1):
        new_grid = []
        for row in range(len(grid)):
            new_row = []
            
            for col in range(len(grid)):
                new_row = []
                for r in range(len(grid)):
                     in grid[row][col][r]
                new_grid.append(new_row)
                stack_map = recursive[grid[row][col]]
                for r in stack_map:
                    new_grid.append(stack_map[r])
                for r in range(len(grid)):
                    new_grid.append(recursive[grid[row][col]][r])
        grid = []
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

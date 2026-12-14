#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import heapq


left_right = {}
left_up = {}
left_down = {}
up_right = {}
up_down = {}
down_right = {}


def show_grid(grid):
    for row in grid:
        for template in row:
            print(f"{template}", end="")
        print()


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
    return (mid, 0), (0, mid), (size - 1, mid), (mid, size-1)


def get_distance(grid, start, end):
    # plus one to pass door
    return astar(grid, start, end) + 1


def dfs(grid, position, entrance, distance, min_distance):
    y, x = position
    if x == len(grid) - 1:
        if entrance == "up":
            distance += up_right[grid[y][x]] - 1  # no door to cross
        elif entrance == "left":
            distance += left_right[grid[y][x]] - 1  # no door to cross
        else:
            assert entrance == "down"
            distance += down_right[grid[y][x]] - 1  # no door to cross
        if distance < min_distance:
            return distance
        return min_distance
    if distance > min_distance:
        return min_distance
    if entrance == "up":
        # go left, down, right
        if left_up[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y, x+1), "left", distance + left_up[grid[y][x]], min_distance)
        if y < len(grid) - 1 and up_down[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y+1, x), "up", distance + up_down[grid[y][x]], min_distance)
        if up_right[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y, x+1), "left", distance + up_right[grid[y][x]], min_distance)
    elif entrance == "down":
        # go up or right
        if y > 0 and up_down[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y-1, x), "down", distance + up_down[grid[y][x]], min_distance)
        if down_right[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y, x+1), "left", distance + down_right[grid[y][x]], min_distance)
    elif entrance == "right":

    else:
        assert entrance == "left"
        # go up, down, or right
        if y > 0 and left_up[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y-1, x), "down", distance + left_up[grid[y][x]], min_distance)
        if left_right[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y, x+1), "left", distance + left_right[grid[y][x]], min_distance)
        if y < len(grid) - 1 and left_down[grid[y][x]] is not float("inf"):
            min_distance = dfs(grid, (y+1, x), "up", distance + left_down[grid[y][x]], min_distance)
    return min_distance


def main(recursive, mundane, recursions) -> int:
    # strategy: solve each map individually for
    # left -> right, left -> up, left -> down,
    # up -> right, down -> up (reversible),
    # down -> right
    global left_right
    global left_up
    global left_down
    global up_right
    global up_down
    global down_right
    for room, grid in mundane.items():
        doors = get_doors(grid)
        left_right[room] = get_distance(grid, doors[0], doors[3])
        left_up[room] = get_distance(grid, doors[0], doors[1])
        left_down[room] = get_distance(grid, doors[0], doors[2])
        up_down[room] = get_distance(grid, doors[1], doors[2])
        up_right[room] = get_distance(grid, doors[1], doors[3])
        down_right[room] = get_distance(grid, doors[2], doors[3])
        print(room, left_right[room], left_up[room], left_down[room], up_down[room], up_right[room], down_right[room])
    # # solve a template individually
    # for room, grid in recursive.items():
    #     min_distance = float("inf")
    #     for i, row_start in enumerate(grid):
    #         distance = dfs(grid, (i, 0), "left", 0, float("inf"))
    #         if distance < min_distance:
    #             min_distance = distance
    #     print(room, min_distance)
    # # recursive expansion
    # grid = recursive["T"]
    # for r in range(recursions - 1):
    #     new_grid = []
    #     for row in grid:
    #         for i, _ in enumerate(recursive["T"]):
    #             new_row = []
    #             for template in row:
    #                 new_row += recursive[template][i]
    #             new_grid.append(new_row)
    #     grid = new_grid.copy()
    #     print(r, len(grid), len(grid[0]))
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
    print(main(recursive, mundane, 8))

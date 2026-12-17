#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import heapq

from functools import cache


left_right = {}
left_up = {}
left_down = {}
up_right = {}
up_down = {}
down_right = {}

RECURSIVE = {}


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


def bfssimple(grid):
    origin = {}
    queue = []
    found = set()
    solutions = set()
    last_col = len(grid[0]) - 1
    last_row = len(grid) - 1
    for y, row in enumerate(grid):
        if y == len(grid) // 2:
            queue.append(((y, 0), "left", 0))
            found.add(((y, 0), "left", 0))
    while len(queue):
        position, door_from, distance = queue.pop(0)
        y, x = position
        room = grid[y][x]
        # when entered from left
        if door_from == "left" and left_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + left_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "left" and left_up[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + left_up[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "left" and left_down[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + left_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from up
        if door_from == "up" and left_up[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_up[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "up" and up_down[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + up_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "up" and up_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + up_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from down
        if door_from == "down" and down_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + down_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "down" and up_down[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + up_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "down" and left_down[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from right
        if door_from == "right" and left_right[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "right" and up_right[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + up_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "right" and down_right[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + down_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # reached the right
        if x == last_col:
            if door_from == "left" and left_right[room] != float("inf"):
                assert y == len(grid) // 2
                solutions.add(distance + left_right[room] - 1)
                origin[(position, "left", distance + left_right[room] - 1)] = (position, door_from, distance)
            if door_from == "down" and down_right[room] != float("inf"):
                assert y == len(grid) // 2
                solutions.add(distance + down_right[room] - 1)
                origin[(position, "left", distance + down_right[room] - 1)] = (position, door_from, distance)
            if door_from == "up" and up_right[room] != float("inf"):
                assert y == len(grid) // 2
                solutions.add(distance + up_right[room] - 1)
                origin[(position, "left", distance + up_right[room] - 1)] = (position, door_from, distance)
    if not solutions:
        return None
    assert len(solutions) == 1
    position = len(grid) // 2, last_col
    door = "left"
    distance = list(solutions)[0]
    path = []
    while distance > 0:
        # get the opposite door
        if door == "left":
            next_door = "right"
        elif door == "up":
            next_door = "down"
        elif door == "down":
            next_door = "up"
        else:
            next_door = "left"
        position, door, distance = origin[(position, door, distance)]
        path.append((grid[position[0]][position[1]], door, next_door))
    return next(iter(solutions)), path[::-1]


@cache
def bfs(room, start="left", end="right"):
    grid = RECURSIVE[room]
    assert start != end
    origin = {}
    queue = []
    found = set()
    solutions = set()
    last_col = len(grid[0]) - 1
    last_row = len(grid) - 1
    # queue up start positions
    if start == "left":
        for y, _ in enumerate(grid):
            if y == len(grid) // 2:
                queue.append(((y, 0), "left", 0))
                found.add(((y, 0), "left", 0))
    elif start == "right":
        for y, _ in enumerate(grid):
            if y == len(grid) // 2:
                queue.append(((y, last_col), "right", 0))
                found.add(((y, last_col), "right", 0))
    elif start == "down":
        for x, _ in enumerate(grid[0]):
            if x == len(grid[0]) // 2:
                queue.append(((last_row, x), "down", 0))
                found.add(((last_row, x), "down", 0))
    else:
        for x, _ in enumerate(grid[0]):
            if x == len(grid[0]) // 2:
                queue.append(((0, x), "up", 0))
                found.add(((0, x), "up", 0))
    while len(queue):
        position, door_from, distance = queue.pop(0)
        y, x = position
        room = grid[y][x]
        # when entered from left
        if door_from == "left" and left_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + left_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "left" and left_up[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + left_up[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "left" and left_down[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + left_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from up
        if door_from == "up" and left_up[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_up[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "up" and up_down[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + up_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "up" and up_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + up_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from down
        if door_from == "down" and down_right[room] != float("inf") and x < last_col:
            candidate = ((y, x + 1), "left", distance + down_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "down" and up_down[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + up_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "down" and left_down[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_down[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # when entered from right
        if door_from == "right" and left_right[room] != float("inf") and x > 0:
            candidate = ((y, x - 1), "right", distance + left_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "right" and up_right[room] != float("inf") and y > 0:
            candidate = ((y - 1, x), "down", distance + up_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        if door_from == "right" and down_right[room] != float("inf") and y < last_row:
            candidate = ((y + 1, x), "up", distance + down_right[room])
            if candidate not in found:
                queue.append(candidate)
                found.add(candidate)
                origin[candidate] = (position, door_from, distance)
        # see if we have reached our goal tile
        if end == "right":
            if x == last_col:
                if door_from == "left" and left_right[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + left_right[room])
                    origin[(position, "left", distance + left_right[room])] = (position, door_from, distance)
                if door_from == "down" and down_right[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + down_right[room])
                    origin[(position, "left", distance + down_right[room])] = (position, door_from, distance)
                if door_from == "up" and up_right[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + up_right[room])
                    origin[(position, "left", distance + up_right[room])] = (position, door_from, distance)
        elif end == "left":
            if x == 0:
                if door_from == "right" and left_right[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + left_right[room])
                    origin[(position, "right", distance + left_right[room])] = (position, door_from, distance)
                if door_from == "down" and left_down[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + left_down[room])
                    origin[(position, "right", distance + left_down[room])] = (position, door_from, distance)
                if door_from == "up" and left_up[room] != float("inf"):
                    assert y == len(grid) // 2
                    solutions.add(distance + left_up[room])
                    origin[(position, "right", distance + left_up[room])] = (position, door_from, distance)
        elif end == "up":
            if y == 0:
                if door_from == "right" and up_right[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + up_right[room])
                    origin[(position, "down", distance + up_right[room])] = (position, door_from, distance)
                if door_from == "down" and up_down[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + up_down[room])
                    origin[(position, "down", distance + up_down[room])] = (position, door_from, distance)
                if door_from == "left" and left_up[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + left_up[room])
                    origin[(position, "down", distance + left_up[room])] = (position, door_from, distance)
        elif end == "down":
            if y == last_row:
                if door_from == "right" and down_right[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + down_right[room])
                    origin[(position, "up", distance + down_right[room])] = (position, door_from, distance)
                if door_from == "up" and up_down[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + up_down[room])
                    origin[(position, "up", distance + up_down[room])] = (position, door_from, distance)
                if door_from == "left" and left_down[room] != float("inf"):
                    assert x == len(grid[0]) // 2
                    solutions.add(distance + left_down[room])
                    origin[(position, "up", distance + left_down[room])] = (position, door_from, distance)
    if not solutions:
        return None, []
    assert len(solutions) == 1
    if end == "right":
        door = "left"
        position = len(grid) // 2, last_col
    elif end == "left":
        door = "right"
        position = len(grid) // 2, 0
    elif end == "up":
        door = "down"
        position = 0, len(grid[0]) // 2
    elif end == "down":
        door = "up"
        position = last_row, len(grid[0]) // 2
    distance = next(iter(solutions))
    path = []
    while distance > 0:
        # get the opposite door
        if door == "left":
            next_door = "right"
        elif door == "up":
            next_door = "down"
        elif door == "down":
            next_door = "up"
        else:
            next_door = "left"
        position, door, distance = origin[(position, door, distance)]
        path.append((grid[position[0]][position[1]], door, next_door))
    return next(iter(solutions)), path[::-1]


def main(recursive, mundane, recursions) -> int:
    # strategy: solve each mundane map individually for
    # left -> right, left -> up, left -> down,
    # up -> right, down -> up,
    # down -> right
    # then solve each recursion individually
    global left_right
    global left_up
    global left_down
    global up_right
    global up_down
    global down_right
    global RECURSIVE
    RECURSIVE = recursive
    for room, grid in mundane.items():
        doors = get_doors(grid)
        left_right[room] = get_distance(grid, doors[0], doors[3])
        left_up[room] = get_distance(grid, doors[0], doors[1])
        left_down[room] = get_distance(grid, doors[0], doors[2])
        up_down[room] = get_distance(grid, doors[1], doors[2])
        up_right[room] = get_distance(grid, doors[1], doors[3])
        down_right[room] = get_distance(grid, doors[2], doors[3])
        # print(room, left_right[room], left_up[room], left_down[room], up_down[room], up_right[room], down_right[room])
    # solve a recursive region left to right using BFS
    # input trick: same as mundane maps, they all start/end in the middle
    # for room, grid in recursive.items():
    #     solution = bfs(grid)
    #     if solution:
    #         print(room, solution)
    # recursive expansion
    # strategy: memoize bfs and use a counter of (room, start, end)
    # because the path size explodes
    grid = recursive["T"]
    width = len(grid[0])
    cost, path = bfs("T")
    print(0, cost - 1)
    for step in range(1, recursions + 1):
        cost = 0
        new_path = []
        for room, start, end in path:
            partial_cost, partial_path = bfs(room, start, end)
            new_path.extend(partial_path)
            cost += partial_cost
        path = new_path
        print(step, cost - 1)
    #     new_grid = []
    #     for row in grid:
    #         for i in range(width):
    #             new_row = []
    #             for template in row:
    #                 new_row.extend(recursive[template][i])
    #             new_grid.append(new_row)
    #     grid = new_grid
    #     print(step, bfs(grid))
    return cost - 1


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

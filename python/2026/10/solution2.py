#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import heapq


def get_neighbors1(grid, position):
    y, x = position
    neighbors = []
    for dx, dy in [(1, 0), (0, -1), (-1, 0), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            if grid[ny][nx] in [".", "S", "@"]:
                neighbors.append((ny, nx))
    return neighbors


def estimate_distance1(position, end):
    """Manhattan distance"""
    y, x = position
    y_end, x_end = end
    return abs(y - y_end) + abs(x - x_end)


def astar(grid, start, end):
    """Based on pseudocode from
    https://en.wikipedia.org/wiki/A*_search_algorithm
    """
    open_set = []
    heapq.heappush(open_set, (estimate_distance1(start, end), start))
    f_score = {start: estimate_distance1(start, end)}
    g_score = {start: 0}
    # came_from = {}
    while open_set:
        f, position = heapq.heappop(open_set)
        if position == end:
            return f
        for new_position in get_neighbors1(grid, position):
            new_g = g_score[position] + 1
            if new_position not in g_score or new_g < g_score[new_position]:
                # came_from[new_position] = position
                g_score[new_position] = new_g
                f_score[new_position] = new_g + estimate_distance1(new_position, end)
                if new_position not in open_set:
                    heapq.heappush(open_set, (f_score[new_position], new_position))
    return float("inf")


def get_neighbors(grid, positions):
    neighbors = []
    for dx, dy in [(1, 0), (0, -1), (-1, 0), (0, 1)]:
        neighbor = tuple()
        for y, x in positions:
            nx, ny = x + dx, y + dy
            if grid[ny][nx] == "." or grid[ny][nx] == "S" or grid[ny][nx] == "@":
                neighbor += ((ny, nx),)
            else:
                # this one doesn't move
                neighbor += ((y, x),)
        if neighbor != positions:
            neighbors.append(neighbor)
    return neighbors


def estimate_distance(grid, positions, ends):
    """Manhattan distance"""
    maximum_distance = 0
    for (y, x), (y_end, x_end) in zip(positions, ends):
        distance = astar(grid, (y, x), (y_end, x_end))
        if distance > maximum_distance:
            maximum_distance = distance
    return maximum_distance


def astar_in_parallel(grid, starts, ends):
    """Strategy:
    Parallel A*!
    """
    open_set = []
    heapq.heappush(open_set, (estimate_distance(grid, starts, ends), starts))
    f_score = {starts: estimate_distance(grid, starts, ends)}
    g_score = {starts: 0}
    # came_from = {}
    while open_set:
        f, positions = heapq.heappop(open_set)
        if positions == ends:
            return f
        for new_positions in get_neighbors(grid, positions):
            new_g = g_score[positions] + 1
            if new_positions not in g_score or new_g < g_score[new_positions]:
                # came_from[new_positions] = positions
                g_score[new_positions] = new_g
                f_score[new_positions] = new_g + estimate_distance(grid, new_positions, ends)
                if new_positions not in open_set:
                    heapq.heappush(open_set, (f_score[new_positions], new_positions))
    return float("inf")


#def bfs(grid, starts, ends):


def main(regions) -> int:
    total = 1
    for region in regions:
        robots = tuple()
        shelters = tuple()
        for row in range(len(region)):
            for col in range(len(region[0])):
                if region[row][col] == "@":
                    robots += ((row, col),)
                elif region[row][col] == "S":
                    shelters += ((row, col),)
                #print(region[row][col], end="")
            #print()
        # exploit wall structures
        moves = astar_in_parallel(region, robots, shelters)
        #print(moves)
        total *= moves
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    regions = []
    region = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            if not row:
                regions.append(region.copy())
                region = []
            else:
                region.append([tile for tile in row])
    regions.append(region)
    print(main(regions))

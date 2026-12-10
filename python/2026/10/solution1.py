#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import heapq


def get_neighbors(grid, position):
    y, x = position
    neighbors = []
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            if grid[ny][nx] == "." or grid[ny][nx] == "S":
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


def main(regions) -> int:
    total = 1
    for region in regions:
        robots = []
        shelters = []
        for row in range(len(region)):
            for col in range(len(region[0])):
                if region[row][col] == "@":
                    robots.append((row, col))
                elif region[row][col] == "S":
                    shelters.append((row, col))
                #print(region[row][col], end="")
            #print()
        # exploit wall structures
        region_sum = 0
        for robot, shelter in zip(robots, shelters):
            moves = astar(region, robot, shelter)
            region_sum += moves
        total *= region_sum
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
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

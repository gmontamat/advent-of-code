#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from math import sqrt


def main(connections: dict[str, list[str]]) -> int:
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
    # technically speaking, I don't need to build the grid
    # just take the "inner corners" out of the inner pieces
    # so they become the new corner pieces
    while True:
        if len(corner_pieces) == 1:
            return list(corner_pieces)[0]
        print(corner_pieces)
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
    return -1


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

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = [
#     "numpy",
# ]
# ///

import sys

import numpy as np

from itertools import combinations


def main(instructions: list[str]) -> str:
    # solve using linear equations
    # B is +17,-161 from A
    # becomes
    # Bx - Ax = 17
    # By - Ay = -161
    # get all variables
    points = set()
    for instruction in instructions:
        if "from" in instruction:
            points.add(instruction.split()[0])
            points.add(instruction.split()[-1])
        elif "between" in instruction:
            points.add(instruction.split()[0])
            points.add(instruction.split()[-1])
            points.add(instruction.split()[-3])
        else:
            points.add(instruction.split()[0])
    column_map = {point: ctr for ctr, point in enumerate(points)}
    size = len(points)
    # Ax = b
    # Complete rows in A
    A_rows = []
    b = []
    for instruction in instructions:
        if "from" in instruction:
            first = instruction.split()[0]
            second = instruction.split()[-1]
            coords = instruction.split()[2].split(",")
            x = int(coords[0])
            y = int(coords[1])
            row = np.zeros(len(points) * 2)
            row[column_map[first]] = 1
            row[column_map[second]] = -1
            A_rows.append(row)
            b.append(x)
            row = np.zeros(len(points) * 2)
            row[column_map[first] + size] = 1
            row[column_map[second] + size] = -1
            A_rows.append(row)
            b.append(y)
        elif "between" in instruction:
            # X is between A and B  ->  X is the midpoint of A and B
            # 2*Xx - Ax - Bx = 0
            # 2*Xy - Ay - By = 0
            first = instruction.split()[0]
            second = instruction.split()[-3]
            third = instruction.split()[-1]
            row = np.zeros(len(points) * 2)
            row[column_map[first]] = 2
            row[column_map[second]] = -1
            row[column_map[third]] = -1
            A_rows.append(row)
            b.append(0)
            row = np.zeros(len(points) * 2)
            row[column_map[first] + size] = 2
            row[column_map[second] + size] = -1
            row[column_map[third] + size] = -1
            A_rows.append(row)
            b.append(0)
        else:
            assert "is at" in instruction
            first = instruction.split()[0]
            coords = instruction.split()[-1].split(",")
            x = int(coords[0])
            y = int(coords[1])
            row = np.zeros(len(points) * 2)
            row[column_map[first]] = 1
            A_rows.append(row)
            b.append(x)
            row = np.zeros(len(points) * 2)
            row[column_map[first] + size] = 1
            A_rows.append(row)
            b.append(y)
    # solve system
    A = np.vstack(A_rows)
    b = np.array(b)
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    # format result
    col = column_map["X"]
    print(f"X: ({x[col]},{x[col + size]})")
    return 0


def mainbad(instructions: list[str]) -> str:
    positions = {}
    distances = {}
    # distances between points
    for instruction in instructions:
        if "from" in instruction:
            thing = instruction.split()[0]
            reference = instruction.split()[-1]
            diff = instruction.split()[2].split(",")
            distances[(thing, reference)] = (int(diff[0]), int(diff[1]))
            distances[(reference, thing)] = (-int(diff[0]), -int(diff[1]))
    changes = True
    while changes:
        changes = False
        print(len(positions))
        # update known distances
        for p1, p2 in list(combinations(positions, 2)):
            if (p1, p2) not in distances:
                distances[(p1, p2)] = (
                    positions[p1][0] - positions[p2][0],
                    positions[p1][1] - positions[p2][1]
                )
            if (p2, p1) not in distances:
                distances[(p2, p1)] = (
                    positions[p2][0] - positions[p1][0],
                    positions[p2][1] - positions[p1][1]
                )
        for instruction in instructions:
            thing = instruction.split()[0]
            if (thing in positions and
                "from" in instruction and
                instruction.split()[-1] not in positions):
                    # reverse from!
                    changes = True
                    reference = instruction.split()[-1]
                    diff = instruction.split()[2].split(",")
                    coord = positions[thing]
                    positions[reference] = (
                        coord[0] - int(diff[0]),
                        coord[1] - int(diff[1])
                    )
                    continue
            if thing in positions and "between" in instruction:
                reference1 = instruction.split()[-1]
                reference2 = instruction.split()[-3]
                if reference1 in positions and reference2 in positions:
                    # instruction is solved
                    continue
                else:
                    # reverse between!
                    if reference1 in positions:
                        dx = positions[reference1][0] - positions[thing][0]
                        dy = positions[reference1][1] - positions[thing][1]
                        positions[reference2] = (
                            positions[thing][0] - dx,
                            positions[thing][1] - dy
                        )
                        changes = True
                        continue
                    elif reference2 in positions:
                        dx = positions[reference2][0] - positions[thing][0]
                        dy = positions[reference2][1] - positions[thing][1]
                        positions[reference1] = (
                            positions[thing][0] - dx,
                            positions[thing][1] - dy
                        )
                        changes = True
                        continue
                    else:
                        # no positions but maybe distance between positions?
                        # A is at 0,0
                        # A is between SHOVEL and X
                        # SHOVEL is 10,10 from X
                        if (reference1, reference2) in distances:
                            changes = True
                            positions[reference1] = (
                                positions[thing][0] - distances[objs][0] // 2,
                                positions[thing][1] - distances[objs][1] // 2
                            )
                            positions[reference2] = (
                                positions[thing][0] + distances[objs][0] // 2,
                                positions[thing][1] + distances[objs][1] // 2
                            )
                            continue
                        else:
                            print((reference1, reference2))
            if thing in positions:
                continue
            # see if we can add position
            if "is at" in instruction:
                coord = instruction.split()[-1].split(",")
                x, y = int(coord[0]), int(coord[1])
                changes = True
                positions[thing] = (x, y)
            elif "from" in instruction:
                reference = instruction.split()[-1]
                if reference not in positions:
                    continue
                changes = True
                diff = instruction.split()[2].split(",")
                coord = positions[reference]
                positions[thing] = (
                    coord[0] + int(diff[0]),
                    coord[1] + int(diff[1])
                )
            else:
                assert "between" in instruction
                reference1 = instruction.split()[-3]
                reference2 = instruction.split()[-1]
                if reference1 not in positions or reference2 not in positions:
                    continue
                changes = True
                coord1 = positions[reference1]
                coord2 = positions[reference2]
                positions[thing] = (
                    (coord1[0] + coord2[0]) // 2,
                    (coord1[1] + coord2[1]) // 2
                )
    return ",".join([str(i) for i in positions["X"]])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    instructions = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            instructions.append(row)
    print(main(instructions))

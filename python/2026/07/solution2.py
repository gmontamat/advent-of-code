#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = [
#     "numpy",
# ]
# ///

import numpy as np
import sys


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
    return f"{round(x[col])},{round(x[col + size])}"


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

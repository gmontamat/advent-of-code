#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(instructions: list[str]) -> str:
    positions = {}
    changes = True
    while changes:
        changes = False
        for instruction in instructions:
            thing = instruction.split()[0]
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
        if "SHOVEL" in positions:
            break
    return ",".join([str(i) for i in positions["SHOVEL"]])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    instructions = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            instructions.append(row)
    print(main(instructions))

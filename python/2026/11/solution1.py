#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(instructions: list[str], input: int) -> int:
    acc = input
    for instruction in instructions:
        instruction = instruction.split()
        if "if" in instruction:
            cond = instruction[-2]
            number = int(instruction[-1])
            if cond == "<":
                if acc >= number:
                    continue
            elif cond == ">":
                if acc <= number:
                    continue
            else:
                raise
        if "acc" == instruction[2]:
            if instruction[3] == "+":
                acc += int(instruction[4])
            elif instruction[3] == "-":
                acc -= int(instruction[4])
            else:
                raise
        else:
            if instruction[3] == "+":
                acc = int(instruction[2]) + acc
            elif instruction[3] == "-":
                acc = int(instruction[2]) - acc
            else:
                raise
    return acc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    instructions = []
    with open(file_path, "r") as fin:
        for line in fin:
            instructions.append(line.strip())
    print(main(instructions, 2026))

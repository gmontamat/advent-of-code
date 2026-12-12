#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def run(instructions: list[str], input: int) -> int:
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


def reverse(instructions: list[str], acc: int) -> int:
    numbers = [acc]
    for c, instruction in enumerate(instructions[::-1]):
        plus = instruction.split()[3] == "+"
        operand = int(instruction.split()[4]) if plus else int(instruction.split()[2])
        if "if" not in instruction:
            for i, number in enumerate(numbers):
                if plus:
                    numbers[i] -= operand
                else:
                    numbers[i] = operand - numbers[i]
        else:
            lt = instruction.split()[-2] == "<"
            ref = int(instruction.split()[-1])
            additional = []
            for i, number in enumerate(numbers):
                if plus:
                    candidate = number - operand
                else:
                    candidate = operand - number
                if lt and number >= ref:
                    numbers[i] = number
                    if candidate < ref:
                        additional.append(candidate)
                elif (not lt) and number <= ref:
                    numbers[i] = number
                    if candidate > ref:
                        additional.append(candidate)
                else:
                    if lt and candidate < ref:
                        numbers[i] = candidate
                    elif not lt and candidate > ref:
                        numbers[i] = candidate
                    else:
                        numbers[i] = None
            numbers = sorted([n for n in set(numbers + additional) if n])
        #print(c, len(numbers))
    return len(numbers)


def consolidate(number_ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    number_ranges.sort()
    consolidated = []
    start, end =  number_ranges[0]
    for next_start, next_end in number_ranges[1:]:
        assert next_end >= next_start
        if next_start > end + 1:
            consolidated.append((start, end))
            start, end = next_start, next_end
        else:
            end = max(end, next_end)
    consolidated.append((start, end))
    return consolidated


def reverse_smart(instructions: list[str], acc: int) -> int:
    # strategy: use number ranges, they don't explode
    numbers = [(acc, acc)]
    for instruction in instructions[::-1]:
        plus = instruction.split()[3] == "+"
        operand = int(instruction.split()[4]) if plus else int(instruction.split()[2])
        if "if" not in instruction:
            for i, (lb, ub) in enumerate(numbers):
                if plus:
                    lb = lb - operand
                    ub = ub - operand
                else:
                    ub, lb = operand - lb, operand - ub
                numbers[i] = (lb, ub)
        else:
            lt = instruction.split()[-2] == "<"
            ref = int(instruction.split()[-1])
            additional = []
            for i, (lb, ub) in enumerate(numbers):
                if plus:
                    candidate_lb = lb - operand
                    candidate_ub = ub - operand
                else:
                    candidate_ub = operand - lb
                    candidate_lb = operand - ub
                if lt:  # if acc < 2385
                    if lb >= ref:
                        numbers[i] = (lb, ub)
                        if candidate_ub < ref:
                            additional.append((candidate_lb, candidate_ub))
                        elif candidate_lb < ref <= candidate_ub:
                            additional.append((candidate_lb, ref-1))
                    elif ub >= ref > lb:
                        numbers[i] = (ref, ub)
                        if candidate_ub < ref:
                            additional.append((candidate_lb, candidate_ub))
                        elif candidate_lb < ref <= candidate_ub:
                            additional.append((candidate_lb, ref-1))
                    else:
                        if candidate_ub < ref:
                            numbers[i]  = (candidate_lb, candidate_ub)
                        elif candidate_lb < ref <= candidate_ub:
                            numbers[i] = (candidate_lb, ref-1)
                        else:
                            # we can't reach these values
                            numbers[i] = None
                else:  # if acc > 2380
                    if ub <= ref:
                        numbers[i] = (lb, ub)
                        if candidate_lb > ref:
                            additional.append((candidate_lb, candidate_ub))
                        elif candidate_ub > ref >= candidate_lb:
                            additional.append((ref+1, candidate_ub))
                    elif lb <= ref < ub:
                        numbers[i] = (lb, ref)
                        if candidate_lb > ref:
                            additional.append((candidate_lb, candidate_ub))
                        elif candidate_ub > ref >= candidate_lb:
                            additional.append((ref+1, candidate_ub))
                    else:
                        if candidate_lb > ref:
                            numbers[i] = (candidate_lb, candidate_ub)
                        elif candidate_ub > ref >= candidate_lb:
                            numbers[i] = (ref+1, candidate_ub)
                        else:
                            # we can't reach these values
                            numbers[i] = None
            numbers = consolidate([r for r in set(numbers + additional) if r])
    total = 0
    for start, end in numbers:
        total += end - start + 1
    return total


def main(instructions: list[str], number: int) -> int:
    return reverse_smart(instructions, number)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    instructions = []
    with open(file_path, "r") as fin:
        for line in fin:
            instructions.append(line.strip())
    print(main(instructions, 2026))

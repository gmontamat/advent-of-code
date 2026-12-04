#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def match(barcode: str, instruction: str) -> bool:
    for i, lb in enumerate(barcode):
        li = instruction[i % len(instruction)]
        if lb != "?" and lb != li:
            return False
    return True


def get_values(barcode, idx, length) -> list:
    values = []
    while idx < len(barcode):
        values.append(barcode[idx])
        idx += length
    return list(set(values))


def main(barcodes: list[str]) -> int:
    # now we need to construct the solution instead of being lazy
    barcode = "".join(barcodes)
    instruction = ""
    for b in barcode:
        if b == "?":
            instruction += "*"
        else:
            instruction += b
        # See if instruction is feasible
        candidate = ""
        for idx, li in enumerate(instruction):
            if li == "*":
                values = get_values(barcode, idx, len(instruction))
                if len(values) == 2 and "?" in values:
                    values.sort(reverse=True)
                    candidate += values[0]
                elif len(values) == 1:
                    candidate += values[0]
                else:
                    break  # not feasible
            else:
                candidate += li
        if len(candidate) == len(instruction):
            if match(barcode, candidate):
                return len(candidate)
    return len(barcode)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    barcodes = []
    with open(file_path, "r") as fin:
        for line in fin:
            barcode = line.strip()
            barcodes.append(barcode)
    print(main(barcodes))

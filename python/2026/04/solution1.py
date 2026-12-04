#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from itertools import product


def match(barcode: str, instruction: str) -> bool:
    for i, lb in enumerate(barcode):
        li = instruction[i % len(instruction)]
        if lb != "?" and lb != li:
            return False
    return True


def main(barcodes: list[str]) -> int:
    total = 0
    for barcode in barcodes:
        # barcodes are small so we can try all permutations
        unique = list(set([l for l in barcode if l != "?"]))
        if len(unique) <= 1:
            total += 1
            continue
        for size in range(len(unique), len(barcode) + 1):
            found = False
            candidates = [
                "".join(item)
                for item in product("".join(unique), repeat=size)
                if len(set(item)) == len(unique)  # has to have all letters
            ]
            for candidate in candidates:
                if match(barcode, candidate):
                    found = True
                    break
            if found:
                total += size
                break
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    barcodes = []
    with open(file_path, "r") as fin:
        for line in fin:
            barcode = line.strip()
            barcodes.append(barcode)
    print(main(barcodes))

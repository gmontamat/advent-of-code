#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(id_list: list) -> int:
    counts = {}
    for _id in id_list:
        if _id not in counts:
            counts[_id] = 1
        else:
            counts[_id] += 1
    freqs = []
    for _, count in counts.items():
        freqs.append(count)
    freqs.sort()
    freqs = freqs[-3:]
    total = 1
    for _id, count in counts.items():
        if count in freqs:
            total *= _id
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    list1 = []
    with open(file_path, "r") as fin:
        for line in fin:
            l1 = line.strip()
            list1.append(int(l1))
    print(main(list1))

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys

from collections import Counter
from math import prod


def main(id_list: list) -> int:
    """Pythonic solution"""
    counts = Counter(id_list).most_common()[-3:]
    return prod(_id for _id, _ in counts)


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

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def main(string: str, start: int, length: int) -> str:
    n = 0
    while len(string) < start + length:
        n += 1
        chars = string[(n-1):(n-1)+n]
        string += chars[::-1]
        # print(chars, string)
    return string[(start-1):(start-1)+length]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        seed = fin.readline().strip().split(":")[-1].strip()
        start = int(fin.readline().strip().split(":")[-1].strip())
        length = int(fin.readline().strip().split(":")[-1].strip())
    print(main(seed, start, length))

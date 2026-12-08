#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def naive(string: str, start: int, length: int) -> str:
    n = 0
    while len(string) < start + length:
        n += 1
        chars = string[(n-1):(n-1)+n]
        string += chars[::-1]
        # print(chars, string)
    return string[(start-1):(start-1)+length]


def main(string: str, start: int, length: int) -> str:
    start += 100000000000000
    # don't build the string!
    # focus on one letter of the password
    # see where it was copied from (and so on)
    # 1 + 2 + 3 + 4 + ... + N-1 + N = (N+1)*N/2
    # at step N, the length is: len(seed) + (N+1)*N/2
    # len(seed) + (N+1)*N/2 >= start + length
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    with open(file_path, "r") as fin:
        seed = fin.readline().strip().split(":")[-1].strip()
        start = int(fin.readline().strip().split(":")[-1].strip())
        length = int(fin.readline().strip().split(":")[-1].strip())
    print(main(seed, start, length))

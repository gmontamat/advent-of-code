#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
import math


def get_steps(position: int, seedlen: int):
  return (math.isqrt(8 * (position - seedlen) - 7) + 1) // 2


def first_occurrence(k: int, seedlen: int):
  return k * (k - 1) // 2 + 1 + seedlen


def main(seed: str, start: int, length: int) -> str:
    start += 100000000000000
    # don't build the string!
    # focus on one letter of the password
    # see where it was copied from (and so on and so forth)
    seedlen = len(seed)
    password = ""
    for position in range(start, start + length):
        while position > seedlen:
            steps = get_steps(position, seedlen)  # steps needed to get there
            starter = first_occurrence(steps, seedlen)
            ender = starter + steps
            position = steps + (ender - position - 1)
        password += seed[position-1]
    return password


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

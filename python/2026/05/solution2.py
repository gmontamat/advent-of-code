#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys
# import random

sys.setrecursionlimit(10000)


def press(current: int, button: str) -> int:
    if button[0] == "*":
        if current * int(button[1:]) > 9999:
            return current
        return current * int(button[1:])
    elif button[0] == "/":
        return current // int(button[1:])
    elif "->" in button:
        nums = button.split("->")
        assert len(nums) == 2
        current = str(current)
        new = ""
        for digit in current:
            if digit == nums[0]:
                new += nums[1]
            else:
                new += digit
        return int(new)
    elif button == "oct":
        if len(format(current, 'o')) > 4:
            return current
        return int(format(current, 'o'))
    elif button == "bksp":
        current = str(current)[:-1]
        if not len(current):
            return 0
        return int(current)
    else:
        assert button.isdigit()
        if current > 999:
           return current
        return int(str(current) + button)


def propagate(current: int, presses: int, found: dict[int, int], parents: dict[int, int]):
    for child, parent in parents.items():
        if parent == current:
            assert presses + 1 < found[child]
            found[child] = presses + 1
            propagate(child, presses + 1, found, parents)


def dfs(buttons: list[str], presses: int, current: int, prev: int, found: dict[int, int], parents: dict[int, int]):
    print(len(found))
    found[current] = presses  # this is a new minimum for this number
    if prev is not None:
        parents[current] = prev   # this is its new new father
    # Propagate current min to all numbers that came from me because now I am faster
    propagate(current, presses, found, parents)
    # Keep searching
    for button in buttons:
        candidate = press(current, button)
        if candidate not in found or found[candidate] > presses + 1:
            dfs(buttons, presses + 1, candidate, current, found, parents)


def main(buttons: list[str]) -> int:
    found = dict()
    parents = dict()
    dfs(buttons, 0, 0, None, found, parents)
    return sum(found.keys())


if __name__ == "__main__":
    # Unit tests
    assert press(0, "3") == 3
    assert press(3, "3") == 33
    assert press(0, "*11") == 0
    assert press(123, "*11") == 1353
    assert press(118, "/7") == 16
    assert press(16, "/7") == 2
    assert press(101, "1->8") == 808
    assert press(0, "0->8") == 8
    assert press(123, "oct") == 173
    assert press(173, "oct") == 255
    assert press(26, "bksp") == 2
    assert press(2, "bksp") == 0
    assert press(1000, "1") == 1000
    assert press(999, "2") == 9992
    assert press(4096, "*2") == 8192
    assert press(8192, "*2") == 8192
    # Code
    if len(sys.argv) < 2:
        print("Usage: solution2.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    buttons = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            buttons.extend([button[1:-1] for button in row.split()])
    print(main(buttons))

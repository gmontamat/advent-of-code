#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14,<3.15"
# ///

import sys


def press(current: int, button: str) -> int:
    if button[0] == "*":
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
        return int(format(current, 'o'))
    elif button == "bksp":
        current = str(current)[:-1]
        if not len(current):
            return 0
        return int(current)
    else:
        assert button.isdigit()
        return int(str(current) + button)


def dfs(buttons: list[str], presses: int, current: int, found: dict[int, int]):
    if current in found and presses > found[current]:
        # do not search further, we already arrived here with fewer presses
        return
    found[current] = presses
    if presses == 3:
        return
    for button in buttons:
        dfs(buttons, presses + 1, press(current, button), found)


def main(buttons: list[str]) -> int:
    found = dict()
    dfs(buttons, 0, 0, found)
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
    # Code
    if len(sys.argv) < 2:
        print("Usage: solution1.py <file>")
        sys.exit(0)
    file_path = sys.argv[1]
    buttons = []
    with open(file_path, "r") as fin:
        for line in fin:
            row = line.strip()
            buttons.extend([button[1:-1] for button in row.split()])
    print(main(buttons))

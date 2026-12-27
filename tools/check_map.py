#!/usr/bin/env python3
"""Verify the dungeon map in index.html is solvable.

Checks:
- the map is rectangular and has exactly one start, door, and stairs
- the iron key (1,1) is reachable without opening the door
- the stairs are NOT reachable without opening the door
- every floor tile is reachable once the door is open
"""
import re
import sys
from collections import deque
from pathlib import Path

html = (Path(__file__).parent.parent / "index.html").read_text(encoding="utf-8")
rows = re.findall(r'"([#\.DSP]{8,})"', html.split("const MAP")[1].split("];")[0])
assert rows, "MAP not found"
w = len(rows[0])
assert all(len(r) == w for r in rows), "map rows have different widths"
flat = "".join(rows)
for ch in "PDS":
    assert flat.count(ch) == 1, f"expected exactly one {ch!r}, got {flat.count(ch)}"

def find(ch):
    for y, row in enumerate(rows):
        if ch in row:
            return row.index(ch), y
    raise AssertionError(ch)

def reachable(door_open):
    start = find("P")
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < len(rows)) or (nx, ny) in seen:
                continue
            t = rows[ny][nx]
            if t == "#" or (t == "D" and not door_open):
                continue
            seen.add((nx, ny))
            queue.append((nx, ny))
    return seen

closed = reachable(door_open=False)
opened = reachable(door_open=True)
key = (1, 1)
stairs = find("S")
assert key in closed, "iron key is not reachable without the door"
assert stairs not in closed, "stairs are reachable without opening the door"
floors = {(x, y) for y, row in enumerate(rows) for x, t in enumerate(row) if t != "#"}
unreached = floors - opened
assert not unreached, f"unreachable floor tiles: {sorted(unreached)}"
print(f"OK: {w}x{len(rows)} map, key reachable, stairs gated by door, "
      f"all {len(floors)} floor tiles reachable with door open")

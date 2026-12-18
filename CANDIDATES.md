# Design notes for the maze sprint

Brief in short: one shortest-path length per maze, -1 when the
exit is unreachable, with a 1.9 second cap per test file.

Designs weighed:
- Single-source BFS with a deque, tuple coordinates and explicit
  bounds checks: obviously correct, but sweeps the whole reachable
  area and allocates a tuple for every cell it touches.
- A* guided by Manhattan distance: fewer cells on open mazes, but
  heap overhead on every expansion, and corridor mazes give the
  heuristic almost nothing to work with.
- Bidirectional BFS on a wall-padded flat bytes board, always
  growing the smaller frontier: the shipped design.

Why it wins: meeting in the middle roughly halves the visited
area, padding removes edge checks from the inner loop, and flat
integer positions with distance lists avoid tuple and set
overhead entirely.

Build-time evidence: 6,000 random mazes (1-40 rows and columns,
wall density from none to 70%, including single-row, single-column
and unreachable cases) matched a naive BFS exactly, with no
mismatches. An open 600x600 maze, a serpentine 400x800 maze with
a path over 160,000 steps, and a 25%-wall 600x600 maze each
solved in roughly 0.11-0.12 seconds locally. The naive reference
and a smoke test stay in main.py, off the graded path.

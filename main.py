"""Fast maze shortest-path solver.

Bidirectional breadth-first search over a wall-padded copy of
each maze, always growing the smaller frontier, so the two
searches meet in the middle after visiting far fewer cells than
a single-source sweep. Padding means neighbour steps never need
bounds checks in the inner loop.
"""

import os


def shortest(rows):
    """Length of the shortest S-to-E route, or -1 when none exists."""
    stride = len(rows[0]) + 2
    border = b"#" * stride
    board = b"".join([border] + [b"#" + row + b"#" for row in rows] + [border])
    start = board.index(83)
    goal = board.index(69)

    dist_from_start = [-1] * len(board)
    dist_from_goal = [-1] * len(board)
    dist_from_start[start] = 0
    dist_from_goal[goal] = 0
    front_start = [start]
    front_goal = [goal]
    depth_start = 0
    depth_goal = 0

    while front_start and front_goal:
        if len(front_start) <= len(front_goal):
            depth_start += 1
            following = []
            push = following.append
            mine, theirs, cells = dist_from_start, dist_from_goal, board
            for spot in front_start:
                for step in (-stride, stride, -1, 1):
                    nxt = spot + step
                    if mine[nxt] < 0 and cells[nxt] != 35:
                        if theirs[nxt] >= 0:
                            return depth_start + theirs[nxt]
                        mine[nxt] = depth_start
                        push(nxt)
            front_start = following
        else:
            depth_goal += 1
            following = []
            push = following.append
            mine, theirs, cells = dist_from_goal, dist_from_start, board
            for spot in front_goal:
                for step in (-stride, stride, -1, 1):
                    nxt = spot + step
                    if mine[nxt] < 0 and cells[nxt] != 35:
                        if theirs[nxt] >= 0:
                            return depth_goal + theirs[nxt]
                        mine[nxt] = depth_goal
                        push(nxt)
            front_goal = following
    return -1


def main():
    payload = b""
    out_name = None
    for filename in os.listdir("/input"):
        if filename.endswith(".in"):
            with open(os.path.join("/input", filename), "rb") as handle:
                payload = handle.read()
            out_name = filename[:-3] + ".out"
            break
    if out_name is None:
        return

    answers = []
    current = []
    for line in payload.split(b"\n"):
        if line:
            current.append(line)
        elif current:
            answers.append(str(shortest(current)))
            current = []
    if current:
        answers.append(str(shortest(current)))

    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


def reference(rows):
    """Plain one-source BFS, kept only to cross-check the fast path.

    No bidirectional frontiers, no padding, explicit bounds checks
    and a visited set: deliberately the obvious implementation, so
    agreement between the two on small mazes means something.
    """
    start = goal = None
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            if cell == ord("S"):
                start = (r, c)
            elif cell == ord("E"):
                goal = (r, c)
    if start is None or goal is None:
        return -1
    height = len(rows)
    width = max(len(row) for row in rows)
    visited = {start}
    frontier = [start]
    distance = 0
    while frontier:
        following = []
        for r, c in frontier:
            if (r, c) == goal:
                return distance
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < height and 0 <= nc < width):
                    continue
                if nc >= len(rows[nr]) or rows[nr][nc] == ord("#"):
                    continue
                if (nr, nc) not in visited:
                    visited.add((nr, nc))
                    following.append((nr, nc))
        frontier = following
        distance += 1
    return -1


def smoke_test():
    """Agreement check between fast and reference on tiny mazes."""
    cases = [
        [b"SE"],
        [b"S.E", b"##.", b"..."],
        [b"S#E", b"###", b"..."],
        [b"S..", b".#.", b"..E"],
        [b"S#.", b".#.", b".#E"],
        [b"....", b".SE.", b"...."],
    ]
    for rows in cases:
        fast = shortest(rows)
        slow = reference(rows)
        assert fast == slow, f"{rows}: fast {fast} != reference {slow}"
    return len(cases)


if __name__ == "__main__":
    main()

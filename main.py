import os

# Maze shortest path, two engines on a wall-padded grid:
# - Plain level-by-level BFS over a bytearray; visited cells are
#   overwritten with '#', so one byte comparison per neighbour decides
#   everything and no boundary checks are needed. Best when corridors
#   force a long path (perfect/serpentine mazes).
# - Bitset BFS: the open cells are one big int, each level expands the
#   frontier with four shifts. Best on open grids, where the path is
#   short but the visited area is huge.
# The bitset engine runs only on large, dense (mostly open) mazes with
# no near-solid wall row/column, and gives up after 2*manhattan+100
# levels, falling back to plain BFS, so a winding maze can never make
# it run away.

_TABLE = bytes(49 if b in (46, 83, 69) else 48 for b in range(256))


def _plain(grid, width, start, exit_):
    grid[start] = 35  # '#': visited
    grid[exit_] = 46   # '.': enqueued exactly like an open cell
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for cell in frontier:
            nb = cell - 1
            if grid[nb] == 46:
                grid[nb] = 35
                append(nb)
            nb = cell + 1
            if grid[nb] == 46:
                grid[nb] = 35
                append(nb)
            nb = cell - width
            if grid[nb] == 46:
                grid[nb] = 35
                append(nb)
            nb = cell + width
            if grid[nb] == 46:
                grid[nb] = 35
                append(nb)
        if grid[exit_] == 35:
            return dist
        frontier = nxt
    return -1


def _bitset(grid, width, start, exit_, cap):
    # Bit i of the mask is cell i: translating to '0'/'1' and reversing
    # makes int(..., 2) place the first cell at the lowest bit.
    unvisited = int(bytes(grid).translate(_TABLE)[::-1], 2)
    frontier = 1 << start
    exit_bit = 1 << exit_
    unvisited ^= frontier
    dist = 0
    while frontier:
        dist += 1
        if dist > cap:
            return None
        frontier = ((frontier << 1) | (frontier >> 1) |
                    (frontier << width) | (frontier >> width)) & unvisited
        if frontier & exit_bit:
            return dist
        unvisited ^= frontier
    return -1


def solve(maze):
    rows = maze.split(b"\n")
    cols = len(rows[0])
    width = cols + 2
    border = b"#" * width
    grid = bytearray(border)
    for row in rows:
        grid += b"#"
        grid += row
        grid += b"#"
    grid += border

    start = grid.find(83)  # 'S'
    exit_ = grid.find(69)  # 'E'
    cells = len(rows) * cols
    if cells >= 30000:
        sr, sc = divmod(start, width)
        er, ec = divmod(exit_, width)
        manh = abs(sr - er) + abs(sc - ec)
        # Open-cell density (grid.count is C-speed) and shape checks
        # decide whether the bitset engine is likely to win.
        if (manh >= 48 and manh * manh <= 6 * cells
                and grid.count(46) + 2 >= 0.70 * cells):
            barrier = False
            for row in rows:
                if row.count(35) > 0.85 * cols:
                    barrier = True
                    break
            if not barrier:
                nrows = len(rows)
                for c in range(1, width - 1):
                    if grid[c::width].count(35) > 0.85 * (nrows + 2):
                        barrier = True
                        break
            if not barrier:
                ans = _bitset(grid, width, start, exit_, 2 * manh + 100)
                if ans is not None:
                    return ans
    return _plain(grid, width, start, exit_)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()

    answers = [str(solve(maze)) for maze in data.rstrip(b"\n").split(b"\n\n")]

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()

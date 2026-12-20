import os

_cache = {}


def _structure(n):
    """Peers and row/column units for an n x n grid, cached per size."""
    got = _cache.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + k for k in range(n) if k != c]
                + [k * n + c for k in range(n) if k != r]
            ))
    units = [tuple(r * n + k for k in range(n)) for r in range(n)]
    units += [tuple(k * n + c for k in range(n)) for c in range(n)]
    cell_units = [(i // n, n + i % n) for i in range(n * n)]
    got = (peers, units, cell_units, (1 << n) - 1)
    _cache[n] = got
    return got


def _propagate(dom, peers, less, greater, units, cell_units, full, stack, dirty):
    """Queue-driven propagation to a fixed point. Mutates dom.

    - a singleton value leaves its row and column;
    - x < y trims y to values above min(x) and x to values below max(y),
      so bounds travel through chains of empty cells;
    - hidden singles: a value that fits in one cell of a row/column
      forces that cell (only units touched since the last sweep).
    Returns False on contradiction.
    """
    inq = bytearray(len(dom))
    for i in stack:
        inq[i] = 1
    # Dirty units as flag + list: cheaper than a set in this hot loop.
    dflag = bytearray(len(units))
    dlist = []
    for u in dirty:
        if not dflag[u]:
            dflag[u] = 1
            dlist.append(u)
    while True:
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[i]:
                    dp = dom[p]
                    if dp & d:
                        nd = dp ^ d
                        if nd == 0:
                            return False
                        dom[p] = nd
                        u, v = cell_units[p]
                        if not dflag[u]:
                            dflag[u] = 1
                            dlist.append(u)
                        if not dflag[v]:
                            dflag[v] = 1
                            dlist.append(v)
                        if not inq[p]:
                            inq[p] = 1
                            stack.append(p)
            mn = (d & -d).bit_length()   # smallest value still possible
            mx = d.bit_length()          # largest value still possible
            keep = ~((1 << mn) - 1)      # values > mn
            for y in less[i]:
                dy = dom[y]
                nd = dy & keep
                if nd != dy:
                    if nd == 0:
                        return False
                    dom[y] = nd
                    u, v = cell_units[y]
                    if not dflag[u]:
                        dflag[u] = 1
                        dlist.append(u)
                    if not dflag[v]:
                        dflag[v] = 1
                        dlist.append(v)
                    if not inq[y]:
                        inq[y] = 1
                        stack.append(y)
            keep = (1 << (mx - 1)) - 1   # values < mx
            for x in greater[i]:
                dx = dom[x]
                nd = dx & keep
                if nd != dx:
                    if nd == 0:
                        return False
                    dom[x] = nd
                    u, v = cell_units[x]
                    if not dflag[u]:
                        dflag[u] = 1
                        dlist.append(u)
                    if not dflag[v]:
                        dflag[v] = 1
                        dlist.append(v)
                    if not inq[x]:
                        inq[x] = 1
                        stack.append(x)
        if not dlist:
            return True
        sweep, dlist = dlist, []
        for u in sweep:
            dflag[u] = 0
            once = 0
            twice = 0
            for i in units[u]:
                d = dom[i]
                twice |= once & d
                once |= d
            if once != full:
                return False
            hidden = once & ~twice
            if hidden:
                for i in units[u]:
                    h = dom[i] & hidden
                    if h and dom[i] != h:
                        if h & (h - 1):
                            return False
                        dom[i] = h
                        a, b = cell_units[i]
                        if not dflag[a]:
                            dflag[a] = 1
                            dlist.append(a)
                        if not dflag[b]:
                            dflag[b] = 1
                            dlist.append(b)
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)



def _search(dom, peers, less, greater, units, cell_units, full, degree,
            stack, dirty):
    if not _propagate(dom, peers, less, greater, units, cell_units, full,
                      stack, dirty):
        return None
    # Branch on the open cell with fewest values; ties go to the cell
    # taking part in the most inequalities.
    best = -1
    best_key = 99
    best_deg = -1
    for i, d in enumerate(dom):
        c = d.bit_count()
        if 1 < c < best_key or (c == best_key and degree[i] > best_deg):
            best = i
            best_key = c
            best_deg = degree[i]
            if c == 2 and degree[i] >= 4:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        a, b = cell_units[best]
        got = _search(child, peers, less, greater, units, cell_units, full,
                      degree, [best], [a, b])
        if got is not None:
            return got
    return None


def solve_one(n, givens, inequalities):
    """givens: list of n*n ints (0 = empty). inequalities: (x, y) cell
    index pairs meaning value[x] < value[y]. Returns list of n*n ints."""
    peers, units, cell_units, full = _structure(n)
    less = [[] for _ in range(n * n)]
    greater = [[] for _ in range(n * n)]
    degree = [0] * (n * n)
    for x, y in inequalities:
        less[x].append(y)
        greater[y].append(x)
        degree[x] += 1
        degree[y] += 1
    dom = []
    stack = []
    for i, g in enumerate(givens):
        if g:
            dom.append(1 << (g - 1))
            stack.append(i)
        else:
            dom.append(full)
            if less[i] or greater[i]:
                stack.append(i)
    solved = _search(dom, peers, less, greater, units, cell_units, full,
                     degree, stack, list(range(2 * n)))
    return [d.bit_length() for d in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = list(map(int, fh.read().split()))
    pos = 1
    out = []
    for _ in range(data[0]):
        n, k = data[pos], data[pos + 1]
        pos += 2
        givens = data[pos:pos + n * n]
        pos += n * n
        inequalities = []
        for _ in range(k):
            r1, c1, r2, c2 = data[pos:pos + 4]
            pos += 4
            inequalities.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, inequalities)
        for r in range(n):
            out.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

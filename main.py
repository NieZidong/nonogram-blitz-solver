import os


def solve_puzzle(n, row_clues, col_clues):
    # Each lane uses (size + 2) bits (size <= n), so n * (n + 2) separates both planes.
    plane = n * (n + 2)
    sides = []
    for clues in (row_clues, col_clues):
        starts = ends = black = tpl_lo = tpl_hi = 0
        guards, owners, set_filled, set_empty = [], [0], [], []
        for i, runs in enumerate(clues):
            pat = 0
            for length in reversed(runs):
                pat = (pat << (length + 1)) | ((1 << length) - 1)
            size = pat.bit_length()
            pos = len(owners) - 1
            e = 1 << size
            w = e - 1
            m = e << 1
            lp = (pat & ~(pat << 1)) | e
            starts |= 1 << pos
            ends |= e << pos
            black |= pat << pos
            tpl_lo |= (w | m) << pos
            tpl_hi |= lp << pos
            guards.append(m << pos)
            set_filled.append((lp << (pos + plane)) | (((w ^ pat) | m) << pos))
            set_empty.append((pat | m) << pos)
            owners.extend([i] * (size + 2))
        cells = [(tpl_hi << plane) | tpl_lo] * n
        sides.append(((starts, ends, black, guards, owners, cells), (cells, set_filled, set_empty)))

    rows = [0] * n
    rev = range(n - 1, -1, -1)
    a, b = sides
    side = 0
    while True:
        state, end, black, guards, owner, cells = a[0]
        cross, set_filled, set_empty = b[1]
        sentinel = end << 1
        prefix = []
        pa = prefix.append
        for cell in cells:
            move = state & cell
            loop = state & (cell >> plane)
            pa((move, loop))
            state = (move << 1) | loop
        pending = 0
        suffix = end
        for x in rev:
            move, loop = prefix[x]
            move &= suffix >> 1
            loop &= suffix
            suffix = move | loop
            free = sentinel & cells[x]
            if free:
                bs = move & black
                filled = free & (sentinel - ((move ^ bs) | loop))
                empty = free & (sentinel - bs)
                chg = filled | empty
                if chg:
                    cells[x] ^= chg
                    if filled:
                        add_black, xb = set_filled[x], 1 << x
                        while filled:
                            y = owner[filled.bit_length()]
                            filled ^= guards[y]
                            if side:
                                rows[x] |= 1 << y
                            else:
                                rows[y] |= xb
                            cross[y] ^= add_black
                    if empty:
                        add_white = set_empty[x]
                        while empty:
                            y = owner[empty.bit_length()]
                            empty ^= guards[y]
                            cross[y] ^= add_white
                    pending = pending or free != chg
                else:
                    pending = 1
        if not pending:
            return rows
        a, b = b, a
        side ^= 1


if __name__ == "__main__":
    env = os.environ.get
    in_dir = env("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = env("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(in_dir)[0]
    ls = os.read(os.open(in_dir + "/" + fn, os.O_RDONLY), 4096).splitlines()
    n = int(ls[0])
    cl = [list(map(int, s.split())) for s in ls[1:]] + [[]] * (2 * n)
    sol = solve_puzzle(n, cl[:n], cl[n : 2 * n])
    out = ("\n".join([f"{x:0{n}b}"[::-1] for x in sol]).replace("0", ".").replace("1", "#") + "\n").encode()
    fd = os.open(
        out_dir + "/" + fn.removesuffix(".in") + ".out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0),
        0o644,
    )
    os.write(fd, out)
    os.close(fd)
    os._exit(0)

import os


def machine(clues):
    starts = ends = black = 0
    guards = []
    owners = [0]
    # Low plane: advance edges and unknown-cell sentinels. High plane: white self-loops.
    plane = len(clues) * (len(clues) + 3)
    set_filled = []
    set_empty = []
    template = 0
    for i, runs in enumerate(clues):
        # In a lane, 1 advances over a filled cell and 0 separates runs.
        pattern = 0
        for length in reversed(runs):
            pattern = (pattern << (length + 1)) | ((1 << length) - 1)
        size = pattern.bit_length()
        start = 1 << (len(owners) - 1)
        end = start << size
        bits = pattern * start
        starts |= start
        ends |= end
        black |= bits
        owners.extend([i] * (size + 2))
        # A filled cell removes white edges; an empty cell removes black edges.
        marks = end << 1
        guards.append(marks)
        loop = (bits & ~(bits << 1)) | end
        fill = (loop << plane) | ((end - start) ^ bits) | marks
        set_filled.append(fill)
        set_empty.append(bits | marks)
        template |= fill | bits
    cells = [template] * len(clues)
    return starts, ends, black, cells, plane, guards, owners, set_filled, set_empty


def solve_puzzle(n, row_clues, col_clues):
    sides = machine(row_clues), machine(col_clues)
    rows = [0] * n
    side = 0
    while True:
        state, end, black, cells, plane, guards, owner, _, _ = sides[side]
        _, _, _, cross, _, _, _, set_filled, set_empty = sides[1 - side]
        sentinel = end << 1
        prefix = []
        for cell in cells:
            move = state & cell
            loop = state & (cell >> plane)
            prefix.append((move, loop))
            state = (move << 1) | loop
        pending = 0
        suffix = end
        for x in range(n - 1, -1, -1):
            move, loop = prefix[x]
            move &= suffix >> 1
            loop &= suffix
            suffix = move | loop
            free = sentinel & cells[x]
            if free:
                # With no support the subtraction leaves the lane's sentinel set.
                black_support = move & black
                white_support = (move ^ black_support) | loop
                filled = free & (sentinel - white_support)
                empty = free & (sentinel - black_support)
                change = filled | empty
                if change:
                    free ^= change
                    cells[x] ^= change
                    add_black, add_white = set_filled[x], set_empty[x]
                    while filled:
                        y = owner[filled.bit_length()]
                        filled ^= guards[y]
                        if side:
                            rows[x] |= 1 << y
                        else:
                            rows[y] |= 1 << x
                        cross[y] ^= add_black
                    while empty:
                        y = owner[empty.bit_length()]
                        empty ^= guards[y]
                        cross[y] ^= add_white
                pending = pending or free
        if not pending:
            return rows
        side ^= 1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + fn, os.O_RDONLY)
    ls = os.read(fd, 65536).splitlines()
    os.close(fd)
    n = int(ls[0])
    ls += [b""] * (2 * n + 1 - len(ls))
    cl = [list(map(int, ls[1 + i].split())) for i in range(2 * n)]
    sol = solve_puzzle(n, cl[:n], cl[n:])
    out = ("\n".join(f"{x:0{n}b}"[::-1] for x in sol) + "\n").encode().translate(bytes.maketrans(b"01", b".#"))
    fd = os.open(
        out_dir + "/" + (fn[:-3] if fn.endswith(".in") else fn) + ".out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0),
        0o644,
    )
    os.write(fd, out)
    os.close(fd)


if __name__ == "__main__":
    main()
    os._exit(0)

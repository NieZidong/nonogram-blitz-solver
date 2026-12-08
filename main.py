from posix import _exit, listdir, open, read, write


def main():
    fn = listdir(b"/input")[0]
    ls = read(open(b"/input/" + fn, 0), 2048).splitlines()
    n = int(ls[0])
    ls += [b""] * (2 * n)
    # Each lane uses (size + 2) bits (size <= n), so n * (n + 2) separates both planes.
    plane = n * (n + 2)
    sides = []
    for block in (ls[1 : n + 1], ls[n + 1 : 2 * n + 1]):
        starts = ends = black = tpl = 0
        guards, owners, sf, se = [], [0], [], []
        for i, line in enumerate(block):
            pat = 0
            for v in map(int, line.split()[::-1]):
                pat = (pat << (v + 1)) | ((1 << v) - 1)
            sz = pat.bit_length()
            st = 1 << (len(owners) - 1)
            en = st << sz
            bits = pat * st
            mk = en << 1
            starts |= st
            ends |= en
            black |= bits
            owners.extend([i] * (sz + 2))
            guards.append(mk)
            fl = (((bits & ~(bits << 1)) | en) << plane) | ((en - st) ^ bits) | mk
            sf.append(fl)
            se.append(bits | mk)
            tpl |= fl | bits
        cells = [tpl] * n
        sides.append(((starts, ends, ends << 1, black, guards, owners, cells), (cells, sf, se)))
    rows = [0] * n
    rev = range(n - 1, -1, -1)
    a, b = sides
    side = 0
    while True:
        state, end, sentinel, black, guards, owner, cells = a[0]
        cross, sf, se = b[1]
        prefix = []
        for cell in cells:
            move = state & cell
            loop = state & (cell >> plane)
            prefix.append((move, loop))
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
                    df, de, xb = sf[x], se[x], 1 << x
                    while filled:
                        y = owner[filled.bit_length()]
                        filled ^= guards[y]
                        if side:
                            rows[x] |= 1 << y
                        else:
                            rows[y] |= xb
                        cross[y] ^= df
                    while empty:
                        y = owner[empty.bit_length()]
                        empty ^= guards[y]
                        cross[y] ^= de
                pending = pending or free != chg
        if not pending:
            break
        a, b = b, a
        side ^= 1
    out = "".join([f"{r:0{n}b}"[::-1] + "\n" for r in rows]).replace("0", ".").replace("1", "#").encode()
    # 577 = O_WRONLY | O_CREAT | O_TRUNC on Linux.
    write(open(b"/output/" + fn[:-3] + b".out", 577, 0o644), out)
    _exit(0)


main()

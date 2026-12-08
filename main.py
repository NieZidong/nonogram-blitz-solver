from posix import _exit, listdir, open, read, write


def main():
    fn = listdir(b"/input")[0]
    ls = read(open(b"/input/" + fn, 0), 2048).splitlines() + [b""] * 52
    n = int(ls[0])
    # Each lane uses (size + 2) bits (size <= n), so n * (n + 2) separates both planes.
    plane = n * (n + 2)
    sides = []
    for k in (1, n + 1):
        starts = ends = black = tpl = 0
        guards, owners, sf, se = [], [0], [], []
        for i, line in enumerate(ls[k : k + n]):
            pat = 0
            for v in map(int, line.split()[::-1]):
                pat = (pat << v + 1) | (1 << v) - 1
            sz = pat.bit_length()
            starts |= (st := 1 << (pos := len(owners) - 1))
            ends |= (en := st << sz)
            black |= (bits := pat << pos)
            owners += [i] * (sz + 2)
            guards.append(mk := en << 1)
            sf.append(fl := (((bits & ~(bits << 1)) | en) << plane) | ((en - st) ^ bits) | mk)
            se.append(bits | mk)
            tpl |= fl | bits
        sides.append((starts, ends, black, guards, owners, [tpl] * n, sf, se))
    rows = [0] * n
    rev = range(n - 1, -1, -1)
    a, b = sides
    side = 0
    pending = 1
    while pending:
        state, end, black, guards, owner, cells = a[:6]
        cross, sf, se = b[5:]
        sentinel = end << 1
        prefix = []
        for cell in cells:
            prefix.append((move := state & cell, loop := state & (cell >> plane)))
            state = (move << 1) | loop
        pending = 0
        suffix = end
        for x in rev:
            move, loop = prefix[x]
            suffix = (move := move & (suffix >> 1)) | (loop := loop & suffix)
            if free := sentinel & cells[x]:
                bs = move & black
                filled = free & (sentinel - ((move ^ bs) | loop))
                empty = free & (sentinel - bs)
                if chg := filled | empty:
                    cells[x] ^= chg
                    df, de = sf[x], se[x]
                    while filled:
                        filled ^= guards[y := owner[filled.bit_length()]]
                        rows[x if side else y] |= 1 << (y if side else x)
                        cross[y] ^= df
                    while empty:
                        empty ^= guards[y := owner[empty.bit_length()]]
                        cross[y] ^= de
                pending = pending or free != chg
        a, b = b, a
        side ^= 1
    # 577 = O_WRONLY | O_CREAT | O_TRUNC on Linux.
    write(open(b"/output/" + fn[:-3] + b".out", 577, 0o644), "".join([f"{r:0{n}b}"[::-1] + "\n" for r in rows]).replace("0", ".").replace("1", "#").encode())
    _exit(0)


main()

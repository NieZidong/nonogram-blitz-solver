import os


def solve_puzzle(n, row_clues, col_clues):
    sides = []
    for cls in (row_clues, col_clues):
        off = m1 = m0s = m0a = ist = ast = lm = hb = 0
        gb, lm1, lm0s, lm0a, gbl = [0] * n, [0] * n, [0] * n, [0] * n, [0]
        for i, cl in enumerate(cls):
            ib = 1 << off
            ist |= ib
            st, l1, la, ls = off, 0, 0, ib
            for l in cl:
                if st > off:
                    la |= 1 << st
                    st += 1
                    ls |= 1 << st
                l1 |= ((1 << l) - 1) << st
                st += l
            ls |= 1 << st
            ast |= 1 << st
            w = st - off + 1
            lm |= ((1 << w) - 1) << off
            g = 1 << (off + w)
            hb |= g
            gb[i] = g
            gbl.extend([i] * (w + 1))
            lm1[i], lm0s[i], lm0a[i] = l1, ls, la
            m1 |= l1
            m0s |= ls
            m0a |= la
            off += w + 1
        sides.append((ist, ast, lm, [m1] * n, [m0s] * n, [m0a] * n, [m1 | m0a] * n, [hb] * n, gb, gbl, lm1, lm0s, lm0a))

    rows = [0] * n
    s = 0
    while True:
        ist, ast, lm, a1, a0s, a0a, adv, unkg, gb, gbl, _, _, _ = sides[s]
        _, _, _, oa1, oa0s, oa0a, oadv, ounkg, ogb, _, olm1, olm0s, olm0a = sides[1 - s]
        st = ist
        fwd = []
        fa = fwd.append
        for ad, s0 in zip(adv, a0s):
            fa(st)
            st = ((st & ad) << 1) | (st & s0)
        b = ast
        still = 0
        for x in range(n - 1, -1, -1):
            fx = fwd[x]
            fb = fx & (b >> 1)
            t1 = fb & a1[x]
            t0 = (fx & b & a0s[x]) | (fb & a0a[x])
            b = t1 | t0
            u = unkg[x]
            if u:
                no = u ^ (u & (t0 + lm))
                nz = u ^ (u & (t1 + lm))
                diff = no | nz
                if diff:
                    u ^= diff
                    unkg[x] = u
                    ogx = ogb[x]
                    if no:
                        os_x, oa_x, xb = olm0s[x], olm0a[x], 1 << x
                        while no:
                            i = gbl[no.bit_length()]
                            no ^= gb[i]
                            if s:
                                rows[x] |= 1 << i
                            else:
                                rows[i] |= xb
                            ounkg[i] ^= ogx
                            oa0s[i] ^= os_x
                            oa0a[i] ^= oa_x
                            oadv[i] ^= oa_x
                    if nz:
                        om1_x = olm1[x]
                        while nz:
                            i = gbl[nz.bit_length()]
                            nz ^= gb[i]
                            ounkg[i] ^= ogx
                            oa1[i] ^= om1_x
                            oadv[i] ^= om1_x
                still |= u
        if not still:
            return rows
        s ^= 1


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

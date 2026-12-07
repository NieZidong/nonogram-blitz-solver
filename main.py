import os

_Z0 = (0, 0, 0, 0, 0)


def solve_puzzle(n, row_clues, col_clues):
    full = (1 << n) - 1
    O = [[0] * n, [0] * n]
    Z = [[0] * n, [0] * n]
    B = [[None] * n, [None] * n]
    S = [[0] * n, [0] * n]
    CL = (row_clues, col_clues)
    bidx = {1 << i: i for i in range(n)}
    ups = [0] * n
    D1 = [0, 0]
    D2 = [0, 0]
    T = [0, 0]

    for s in (0, 1):
        ao, az, bo, bz = O[s], Z[s], O[1 - s], Z[1 - s]
        ab, asum = B[s], S[s]
        for i, cl in enumerate(CL[s]):
            ib = 1 << i
            if not cl:
                if ao[i]:
                    return None
                no, nz, az[i] = 0, full ^ az[i], full
            else:
                sm = sum(cl)
                k = len(cl)
                sl = n - sm - k + 1
                asum[i] = sm
                span = (1 << (sl + 1)) - 1
                pos = mo = 0
                ab[i] = bnds = [0] * k
                for j, l in enumerate(cl):
                    bnds[j] = span << pos
                    if l > sl:
                        mo |= ((1 << (l - sl)) - 1) << (pos + sl)
                    pos += l + 1
                if sl == 0:
                    D2[s] |= ib
                    D1[s] |= ib
                elif sl <= 5:
                    T[s] |= ib
                no, nz = mo & ~ao[i], 0
                if no & az[i]:
                    return None
                ao[i] |= no
            diff = no | nz
            if diff:
                while no:
                    lsb = no & -no
                    no ^= lsb
                    bo[bidx[lsb]] |= ib
                while nz:
                    lsb = nz & -nz
                    nz ^= lsb
                    bz[bidx[lsb]] |= ib
                D2[1 - s] |= D1[1 - s] & diff
                D1[1 - s] |= diff

    def prop(O_, Z_, B_, d1, d2, fast):
        z0 = _Z0
        while d1[0] or d1[1]:
            s = 0 if (d2[0] or (not d2[1] and d1[0])) else 1
            cur = d2[s] or d1[s]
            d2[s] &= ~cur
            d1[s] &= ~cur
            ao, az, bo, bz = O_[s], Z_[s], O_[1 - s], Z_[1 - s]
            acl, ab, asum = CL[s], B_[s], S[s]
            bt, od1, od2 = T[1 - s], d1[1 - s], d2[1 - s]
            while cur:
                ib = cur & -cur
                cur ^= ib
                i = bidx[ib]
                o, z = ao[i], az[i]
                unk = full ^ (o | z)
                if not unk:
                    continue
                sm = asum[i] if fast else -1
                if sm >= 0 and o.bit_count() == sm:
                    no, nz, az[i] = 0, unk, z | unk
                elif sm >= 0 and z.bit_count() == n - sm:
                    no, nz, ao[i] = unk, 0, o | unk
                else:
                    cl = acl[i]
                    bnds = ab[i]
                    k = len(cl)
                    not_one = full ^ o
                    not_one2 = not_one << 1
                    one_l1 = o << 1
                    if z:
                        z2 = z | (z >> 1)
                        z4 = z2 | (z2 >> 2)
                        zs = (0, z, z2, z2 | (z2 >> 1), z4)
                    else:
                        z4, zs = 0, z0
                    f = bnds[0] & (((o & -o) << 1) - 1)
                    for j, lj in enumerate(cl):
                        if j:
                            s2 = f << pl
                            up2 = (s2 | ((not_one2 + s2) ^ not_one2)) & not_one2
                            ups[j - 1] = up2
                            f = bnds[j] & up2
                        zl = zs[lj] if lj <= 4 else 0
                        if lj > 4 and z4:
                            zl, w = z4, 4
                            while (w << 1) <= lj:
                                zl |= zl >> w
                                w <<= 1
                            zl |= zl >> (lj - w)
                        bnds[j] = f = f & ~(zl | one_l1 | (o >> lj))
                        pl = lj + 1
                    if not f:
                        return False
                    b = f
                    hi = o.bit_length() - lj
                    if hi > 0:
                        b &= -(1 << hi)
                        if not b:
                            return False
                    bnds[k - 1] = last_b = b
                    last_l = lj
                    m1 = not_one & (not_one >> 1)
                    m2 = m1 & (m1 >> 2)
                    m4 = m2 & (m2 >> 4)
                    m8 = m4 & (m4 >> 8)
                    a1 = a2 = a3 = can_one = can_zero2 = 0
                    for j in range(k - 1, -1, -1):
                        if j < k - 1:
                            q = b | ((b >> 1) & not_one)
                            q |= (q >> 2) & m1
                            q |= (q >> 4) & m2
                            if m4:
                                q |= (q >> 8) & m4
                                if m8:
                                    q |= (q >> 16) & m8
                            can_zero2 |= ups[j] & q
                            bnds[j] = b = bnds[j] & (q >> (cl[j] + 1))
                        lj = cl[j]
                        if lj == 1:
                            a1 |= b
                        elif lj == 2:
                            a2 |= b
                        elif lj == 3:
                            a3 |= b
                        else:
                            t = b | (b << 1)
                            t |= t << 2
                            w = 4
                            while (w << 1) <= lj:
                                t |= t << w
                                w <<= 1
                            can_one |= t | (t << (lj - w))
                    can_one |= a1 | a2 | (a2 << 1) | a3 | (a3 << 1) | (a3 << 2)
                    mo = full ^ (
                        (can_zero2 >> 1)
                        | (full & -((last_b & -last_b) << last_l))
                        | ((1 << (b.bit_length() - 1)) - 1)
                    )
                    mz = full ^ can_one
                    no, nz = mo & ~o, mz & ~z
                    ao[i], az[i] = mo, mz
                diff = no | nz
                if diff:
                    while no:
                        lsb = no & -no
                        no ^= lsb
                        bo[bidx[lsb]] |= ib
                    while nz:
                        lsb = nz & -nz
                        nz ^= lsb
                        bz[bidx[lsb]] |= ib
                    od2 |= (od1 & diff) | (diff & bt)
                    od1 |= diff
            d1[1 - s], d2[1 - s] = od1, od2
        return True

    D2[0] |= D1[0] & T[0]
    D2[1] |= D1[1] & T[1]
    if not prop(O, Z, B, D1, D2, True):
        return None
    for o, z in zip(O[0], Z[0]):
        if (o | z) != full:
            break
    else:
        return O[0]

    def dfs(O_, Z_, B_):
        for r in range(n):
            unk = full ^ (O_[0][r] | Z_[0][r])
            if unk:
                cb = unk & -unk
                c, rb = bidx[cb], 1 << r
                for v in (1, 0):
                    O1 = [O_[0][:], O_[1][:]]
                    Z1 = [Z_[0][:], Z_[1][:]]
                    B1 = [[b[:] if b else None for b in B_[0]], [b[:] if b else None for b in B_[1]]]
                    (O1 if v else Z1)[0][r] |= cb
                    (O1 if v else Z1)[1][c] |= rb
                    if prop(O1, Z1, B1, [rb, cb], [rb, cb], False):
                        res = dfs(O1, Z1, B1)
                        if res is not None:
                            return res
                return None
        return O_[0]

    return dfs(O, Z, B)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + fn, os.O_RDONLY)
    raw = os.read(fd, 65536)
    os.close(fd)
    ls = raw.splitlines()
    n = int(ls[0])
    ls += [b""] * (2 * n + 1 - len(ls))
    sol = solve_puzzle(
        n,
        [tuple(map(int, ls[1 + i].split())) for i in range(n)],
        [tuple(map(int, ls[1 + n + i].split())) for i in range(n)],
    )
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

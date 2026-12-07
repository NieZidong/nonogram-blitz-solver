import os

_Z0 = (0,) * 27


def solve_line(clues, cp1, bounds, slack, max_l, one, zero, full, ups):
    k = len(clues)
    l0 = clues[0]
    not_one = full ^ one
    not_one2 = not_one << 1
    one_l1 = one << 1

    if zero:
        z1 = zero
        z2 = z1 | (z1 >> 1)
        z4 = z2 | (z2 >> 2)
        if max_l <= 4:
            zs = (0, z1, z2, z2 | (z2 >> 1), z4)
        elif max_l <= 8:
            zs = (0, z1, z2, z2 | (z2 >> 1), z4, z4 | (z4 >> 1), z4 | (z4 >> 2), z4 | (z4 >> 3), z4 | (z4 >> 4))
        else:
            z8 = z4 | (z4 >> 4)
            z16 = z8 | (z8 >> 8)
            zs = [0, z1, z2, z2 | (z2 >> 1), z4, z4 | (z4 >> 1), z4 | (z4 >> 2), z4 | (z4 >> 3), z8] + [
                (z8 | (z8 >> (l - 8))) if l < 16 else (z16 | (z16 >> (l - 16))) for l in range(9, max_l + 1)
            ]
    else:
        zs = _Z0

    f = bounds[0] & ~(zs[l0] | one_l1 | (one >> l0))
    if one:
        f &= ((one & -one) << 1) - 1
    bounds[0] = f
    prev_lp1 = cp1[0]

    for j in range(1, k):
        s2 = f << prev_lp1
        up2 = (s2 | ((not_one2 + s2) ^ not_one2)) & not_one2
        ups[j - 1] = up2
        lj = clues[j]
        f = bounds[j] & up2 & ~(zs[lj] | one_l1 | (one >> lj))
        bounds[j] = f
        prev_lp1 = cp1[j]

    if not f:
        return -1, -1

    b = f
    prev_l = prev_lp1 - 1
    if one:
        hi = one.bit_length() - prev_l
        if hi > 0:
            b &= -(1 << hi)
            if not b:
                return -1, -1
    bounds[k - 1] = b

    m0 = not_one
    m1 = m0 & (m0 >> 1) if slack >= 2 else 0
    m2 = m1 & (m1 >> 2) if slack >= 4 else 0
    m4 = m2 & (m2 >> 4) if slack >= 8 else 0
    m8 = m4 & (m4 >> 8) if slack >= 16 else 0

    a1 = a2 = a3 = a4 = can_one = can_zero2 = 0
    for j in range(k - 1, -1, -1):
        if j < k - 1:
            if one:
                q = b | ((b >> 1) & m0)
                if m1:
                    q |= (q >> 2) & m1
                    if m2:
                        q |= (q >> 4) & m2
                        if m4:
                            q |= (q >> 8) & m4
                            if m8:
                                q |= (q >> 16) & m8
            else:
                q = (1 << b.bit_length()) - 1
            can_zero2 |= ups[j] & q
            b = bounds[j] & (q >> cp1[j])
            bounds[j] = b
        lj = clues[j]
        if lj == 1:
            a1 |= b
        elif lj == 2:
            a2 |= b
        elif lj == 3:
            a3 |= b
        elif lj == 4:
            a4 |= b
        else:
            t = b | (b << 1)
            t |= t << 2
            w = 4
            while (w << 1) <= lj:
                t |= t << w
                w <<= 1
            can_one |= t | (t << (lj - w))

    can_one |= a1
    if a2:
        can_one |= a2 | (a2 << 1)
    if a3:
        can_one |= a3 | (a3 << 1) | (a3 << 2)
    if a4:
        t = a4 | (a4 << 1)
        can_one |= t | (t << 2)
    can_zero = (
        (can_zero2 >> 1)
        | (full & -((bounds[k - 1] & -bounds[k - 1]) << prev_l))
        | ((1 << (b.bit_length() - 1)) - 1)
    )
    return full ^ can_zero, full ^ can_one


def solve_puzzle(n, row_clues, col_clues):
    full = (1 << n) - 1
    O = [[0] * n, [0] * n]
    Z = [[0] * n, [0] * n]
    B = [[None] * n, [None] * n]
    CP1 = [[None] * n, [None] * n]
    SL = [[0] * n, [0] * n]
    SUM = [[0] * n, [0] * n]
    MAXL = [[0] * n, [0] * n]
    CL = (row_clues, col_clues)
    bit_idx = {1 << i: i for i in range(n)}
    lbit = [1 << i for i in range(n)]
    ups = [0] * n
    D1 = [0, 0]
    D2 = [0, 0]
    T = [0, 0]

    for s in (0, 1):
        os_ = 1 - s
        ao, az, bo, bz = O[s], Z[s], O[os_], Z[os_]
        ab, acp1, asl, asum, amax, acl = B[s], CP1[s], SL[s], SUM[s], MAXL[s], CL[s]
        for i, cl in enumerate(acl):
            ibit = lbit[i]
            if not cl:
                if ao[i]:
                    return None
                no, nz, az[i] = 0, full ^ az[i], full
                D1[s] &= ~ibit
                D2[s] &= ~ibit
            else:
                sm = sum(cl)
                k = len(cl)
                sl = n - (sm + k - 1)
                asum[i], asl[i], amax[i] = sm, sl, max(cl)
                if sl == 0:
                    mo = pos = 0
                    for l in cl:
                        mo |= ((1 << l) - 1) << pos
                        pos += l + 1
                    mz = full ^ mo
                    if (mo & az[i]) or (mz & ao[i]):
                        return None
                    no, nz = mo & ~ao[i], mz & ~az[i]
                    ao[i], az[i] = mo, mz
                    D1[s] &= ~ibit
                    D2[s] &= ~ibit
                else:
                    span = (1 << (sl + 1)) - 1
                    pos = mo = 0
                    bnds = [0] * k
                    for j, l in enumerate(cl):
                        bnds[j] = span << pos
                        if l > sl:
                            mo |= ((1 << (l - sl)) - 1) << (pos + sl)
                        pos += l + 1
                    ab[i] = bnds
                    acp1[i] = tuple(l + 1 for l in cl)
                    if sl <= 5:
                        T[s] |= ibit
                    no, nz = mo & ~ao[i], 0
                    if no:
                        if no & az[i]:
                            return None
                        ao[i] |= no
            for mask, dst in ((no, bo), (nz, bz)):
                while mask:
                    lsb = mask & -mask
                    mask ^= lsb
                    dst[bit_idx[lsb]] |= ibit
            diff = no | nz
            if diff:
                D2[os_] |= D1[os_] & diff
                D1[os_] |= diff

    def propagate(O_, Z_, B_, d1, d2, fast_bc):
        while d1[0] or d1[1]:
            if d2[0]:
                s, cur, d2[0] = 0, d2[0], 0
                d1[0] &= ~cur
            elif d2[1]:
                s, cur, d2[1] = 1, d2[1], 0
                d1[1] &= ~cur
            elif d1[0]:
                s, cur, d1[0] = 0, d1[0], 0
            else:
                s, cur, d1[1] = 1, d1[1], 0
            os_ = 1 - s
            ao, az, bo, bz = O_[s], Z_[s], O_[os_], Z_[os_]
            acl, acp1, ab, asl, amax, asum = CL[s], CP1[s], B_[s], SL[s], MAXL[s], SUM[s]
            bt, od1, od2 = T[os_], d1[os_], d2[os_]
            while cur:
                ibit = cur & -cur
                cur ^= ibit
                i = bit_idx[ibit]
                o, z = ao[i], az[i]
                unk = full ^ (o | z)
                if not unk:
                    continue
                if fast_bc:
                    sm = asum[i]
                    if o.bit_count() == sm:
                        no, nz, az[i] = 0, unk, z | unk
                    elif z.bit_count() == n - sm:
                        no, nz, ao[i] = unk, 0, o | unk
                    else:
                        sm = -1
                if not fast_bc or sm < 0:
                    mo, mz = solve_line(acl[i], acp1[i], ab[i], asl[i], amax[i], o, z, full, ups)
                    if mo < 0:
                        return False
                    no, nz = mo & ~o, mz & ~z
                    if no:
                        ao[i] = mo
                    if nz:
                        az[i] = mz
                if no:
                    m = no
                    while m:
                        lsb = m & -m
                        m ^= lsb
                        j = bit_idx[lsb]
                        if bz[j] & ibit:
                            return False
                        bo[j] |= ibit
                if nz:
                    m = nz
                    while m:
                        lsb = m & -m
                        m ^= lsb
                        j = bit_idx[lsb]
                        if bo[j] & ibit:
                            return False
                        bz[j] |= ibit
                diff = no | nz
                if diff:
                    od2 |= (od1 & diff) | (diff & bt)
                    od1 |= diff
            d1[os_], d2[os_] = od1, od2
        return True

    D2[0] |= D1[0] & T[0]
    D2[1] |= D1[1] & T[1]
    if not propagate(O, Z, B, D1, D2, True):
        return None

    def dfs(O_, Z_, B_):
        ro_, rz_, co_, cz_ = O_[0], Z_[0], O_[1], Z_[1]
        br = bc = -1
        bsc = 100
        for r in range(n):
            unk = full ^ (ro_[r] | rz_[r])
            if unk:
                ru = unk.bit_count()
                m = unk
                while m:
                    lsb = m & -m
                    m ^= lsb
                    c = bit_idx[lsb]
                    sc = ru + (full ^ (co_[c] | cz_[c])).bit_count()
                    if sc < bsc:
                        bsc, br, bc = sc, r, c
        if br < 0:
            return ro_
        rbit, cbit = lbit[br], lbit[bc]
        for val in (1, 0):
            O1 = [ro_[:], co_[:]]
            Z1 = [rz_[:], cz_[:]]
            B1 = [[b[:] if b else None for b in B_[0]], [b[:] if b else None for b in B_[1]]]
            if val:
                O1[0][br] |= cbit
                O1[1][bc] |= rbit
            else:
                Z1[0][br] |= cbit
                Z1[1][bc] |= rbit
            if propagate(O1, Z1, B1, [rbit, cbit], [rbit, cbit], False):
                res = dfs(O1, Z1, B1)
                if res is not None:
                    return res
        return None

    for r in range(n):
        if (O[0][r] | Z[0][r]) != full:
            return dfs(O, Z, B)
    return O[0]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fname = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + fname, os.O_RDONLY)
    try:
        raw = os.read(fd, 65536)
    finally:
        os.close(fd)

    lines = raw.splitlines()
    n = int(lines[0])
    need = 2 * n + 1
    if len(lines) < need:
        lines.extend([b""] * (need - len(lines)))

    sol = solve_puzzle(
        n,
        [tuple(map(int, lines[1 + i].split())) for i in range(n)],
        [tuple(map(int, lines[1 + n + i].split())) for i in range(n)],
    )
    out_bytes = ("\n".join(f"{x:0{n}b}"[::-1] for x in sol) + "\n").encode("ascii").translate(
        bytes.maketrans(b"01", b".#")
    )

    out_path = out_dir + "/" + (fname[:-3] if fname.endswith(".in") else fname) + ".out"
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0), 0o644)
    try:
        os.write(fd, out_bytes)
    finally:
        os.close(fd)
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()

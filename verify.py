#!/usr/bin/env python3
"""Independent verifier for publish-1080 (stdlib only).

Reads results.txt lines  f(n,m)=E nodes=N rows: r1 r2 ... rn
and checks, literally from the definitions:
  * each witness has n rows of length m, exactly E ones;
  * no C4: no two rows share >=2 columns (equivalently no rectangle
    of four ones);
  * no C6: no 3 rows and 3 columns contain a 6-cycle, checked by
    enumerating all 3x3 submatrices and all 6 cycle edge-sets;
  * brute-force exact f(n,m) for (4,4) and (5,4) over all matrices,
    compared with the same branch-and-bound logic reimplemented
    independently in alt_verify.py for larger cases;
  * negative controls: tampered witnesses/claims must be rejected.
Optimality for the larger entries rests on solve.c's complete
branch-and-bound (see README/ADVERSARIAL.md), cross-checked by
alt_verify.py on a subset.
"""
import itertools
import re
import sys

LINE = re.compile(r"^f\((\d+),(\d+)\)=(\d+) nodes=(\d+) rows:((?: [01]+)+)$")


def check_witness(n, m, edges, rows):
    assert len(rows) == n, (n, rows)
    assert all(len(r) == m and set(r) <= set("01") for r in rows), rows
    total = sum(r.count("1") for r in rows)
    assert total == edges, (total, edges)
    A = [[int(c) for c in r] for r in rows]
    # C4: rectangle of ones
    for i1, i2 in itertools.combinations(range(n), 2):
        common = sum(1 for j in range(m) if A[i1][j] and A[i2][j])
        assert common <= 1, ("C4", i1, i2)
    # C6: 3 rows, 3 cols, a cycle edge-set fully present
    for I in itertools.combinations(range(n), 3):
        for J in itertools.combinations(range(m), 3):
            for perm in itertools.permutations(J):
                match = {(I[k], perm[k]) for k in range(3)}
                cyc = [(i, j) for i in I for j in J if (i, j) not in match]
                assert not all(A[i][j] for i, j in cyc), ("C6", I, J, perm)
    return True


def brute(n, m):
    best = -1
    for mask in range(1 << (n * m)):
        rows = []
        for i in range(n):
            rows.append("".join(
                "1" if (mask >> (i * m + j)) & 1 else "0"
                for j in range(m)))
        e = bin(mask).count("1")
        if e <= best:
            continue
        try:
            check_witness(n, m, e, rows)
        except AssertionError:
            continue
        best = e
    return best


def main():
    entries = []
    with open("results.txt") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            mt = LINE.match(line)
            assert mt, line
            n, m, e, nodes = (int(mt.group(k)) for k in range(1, 5))
            rows = mt.group(5).split()
            check_witness(n, m, e, rows)
            entries.append((n, m, e))
            print(f"witness OK f({n},{m})={e}")
    assert entries, "no entries"
    # brute-force anchors (independent of solve.c)
    assert brute(4, 4) == 8, brute(4, 4)
    print("brute force f(4,4)=8 OK")
    assert brute(5, 4) == 9, brute(5, 4)
    print("brute force f(5,4)=9 OK (Neuwirth regime, anchor only)")
    # negative controls
    n, m, e = entries[-1]
    rows = None
    with open("results.txt") as fh:
        for line in fh:
            mt = LINE.match(line.strip())
            if mt and int(mt.group(1)) == n and int(mt.group(2)) == m:
                rows = mt.group(5).split()
    bad = ["1" * m] * n
    for label, (ee, rr) in {
        "all-ones witness": (n * m, bad),
        "inflated edge count": (e + 1, rows),
        "duplicated first row": (None, [rows[0]] * n),
    }.items():
        try:
            check_witness(n, m, ee if ee is not None
                          else sum(r.count("1") for r in rr), rr)
        except AssertionError:
            print(f"negative control rejected: {label}")
        else:
            raise SystemExit(f"negative control NOT rejected: {label}")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Second, independent implementation for publish-1080.

Pure-Python branch-and-bound.  Rows are column subsets (bitmasks),
chosen in nondecreasing index order from subsets sorted by decreasing
popcount (breaks row permutations; bound: remaining rows each have
popcount at most the next candidate's).  Cycle checks are incremental
and literal: adding row s creates a C4 iff some earlier row shares
>=2 columns with s; it creates a C6 iff for some two earlier rows
t,u there are distinct columns a in s&t, b in t&u, c in u&s (the
three columns of the cycle, in order).  This is independent code
from solve.c (different language, incremental checks, no shared
source); it re-derives the smaller entries and compares with
results.txt.  An earlier version doing full literal 3x3 checks on
padded matrices timed out (>900 s) and was replaced by this one.
"""
import re
import sys

sys.setrecursionlimit(10000)


def has_distinct_cycle(A, B, C):
    """Distinct a in A, b in B, c in C (bitmasks)?"""
    a = A
    while a:
        abit = a & -a
        a ^= abit
        b = B & ~abit
        while b:
            bbit = b & -b
            b ^= bbit
            if C & ~abit & ~bbit:
                return True
    return False


def exact(n, m):
    cand = sorted(range(1 << m),
                  key=lambda s: (-bin(s).count("1"), s))
    pop = [bin(s).count("1") for s in cand]
    best = [0]
    chosen = []

    def ok(s):
        for t in chosen:
            if bin(s & t).count("1") >= 2:
                return False
        for i in range(len(chosen)):
            for j in range(i + 1, len(chosen)):
                t, u = chosen[i], chosen[j]
                if has_distinct_cycle(s & t, t & u, u & s):
                    return False
        return True

    def dfs(start, cur):
        if len(chosen) == n:
            if cur > best[0]:
                best[0] = cur
            return
        rem = n - len(chosen)
        for idx in range(start, len(cand)):
            if cur + rem * pop[idx] <= best[0]:
                break
            s = cand[idx]
            if not ok(s):
                continue
            chosen.append(s)
            dfs(idx, cur + pop[idx])
            chosen.pop()

    dfs(0, 0)
    return best[0]


def main():
    claimed = {}
    pat = re.compile(r"^f\((\d+),(\d+)\)=(\d+)")
    with open("results.txt") as fh:
        for line in fh:
            mt = pat.match(line.strip())
            if mt:
                claimed[(int(mt.group(1)), int(mt.group(2)))] = \
                    int(mt.group(3))
    for (n, m) in [(5, 5), (6, 6), (7, 6), (7, 7), (8, 6), (8, 7), (9, 7),
             (10, 7), (11, 7), (8, 8), (9, 8)]:
        val = exact(n, m)
        assert claimed[(n, m)] == val, ((n, m), val, claimed[(n, m)])
        print(f"alt exact f({n},{m})={val} matches results.txt",
              flush=True)
    print("ALT CHECKS PASS")


if __name__ == "__main__":
    main()

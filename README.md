# Erdős problem #1080 — exact small f(n,m) near the square (finite partial)

David Balsa <davidbp87@gmail.com>

## Claim (finite partial only)

Let f(n,m) be the maximum number of edges in a bipartite graph with
parts of sizes n and m containing no C4 and no C6. We compute exactly:

| (n,m) | f(n,m) | (n,m) | f(n,m) |
|---|---|---|---|
| (5,5) | 10 | (9,7) | 19 |
| (6,6) | 13 | (9,8) | 20 |
| (7,6) | 14 | (9,9) | 22 |
| (7,7) | 16 | (10,7) | 20 |
| (8,6) | 16 | (10,8) | 22 |
| (8,7) | 17 | (10,9) | 24 |
| (8,8) | 19 | (11,7) | 22 |

with extremal graphs in `results.txt`. The square diagonal is
f(5,5),…,f(9,9) = 10, 13, 16, 19, 22 (= 3k−5 for k = 5,…,9 in the
computed range; no general formula is claimed).

This is a finite table only. Erdős problem #1080 itself (does ≥ cn
edges with one part ⌊n^{2/3}⌋ force a C6?) was answered negatively
long ago; nothing here improves the asymptotic bounds, and the table
is not prize-eligible.

## Problem and prior work (declared)

de Caen–Székely (1992) disproved the original question via f(n,m),
with bounds including n^{10/9} ≫ f(n,⌊n^{2/3}⌋) ≫ n^{58/57+o(1)} and
f(n,m) ≪ (nm)^{2/3} for n^{1/2} ≤ m ≤ n (also attributed to
Faudree–Simonovits). Lazebnik–Ustimenko–Woldar (1994) improved the
lower bound to n^{16/15+o(1)}; Mellinger–Mubayi finite-geometry
constructions discuss f(n,m) and girth-8 bipartite graphs.
Afzaly–McKay combinatorial data tables give extremal graphs for fixed
total vertex count and forbidden cycle collections (including girth
≥ 8) — related, but not fixed part sizes f(n,m).

Neuwirth's results (arXiv:math/0102210, "The size of bipartite graphs
with girth eight") determine two regimes, and we exclude both from
any novelty claim:
- Very unbalanced: if the larger part is at least ⌊h²/4⌋ where h is
  the smaller part, then f = larger + ⌊h²/4⌋ exactly (also the subject
  of December 2026 arXiv:2612.06440 and OEIS A397315 on
  lattice-rectangle blackouts). Every pair in our table has
  larger part < ⌊smaller²/4⌋ (e.g. (8,6): 8 < 9; (10,7): 10 < 12;
  (11,7): 11 < 12), so none lies in that regime. In particular the
  small asymmetric cases (n,⌊n^{2/3}⌋) for n < 64 are already
  Neuwirth-determined and are not claimed.
- Neuwirth's cubic inequality e³ − (v+w)e² + 2vwe − v²w² ≤ 0 caps e
  for parts v,w. For (5,5), (6,6), (7,7), (8,6), (8,8), (9,7),
  (10,9), (11,7) our value equals that cap, so those entries are
  determined by Neuwirth's inequality plus our witness construction
  (the witness shows the cap is attained). For (7,6), (8,7), (9,8),
  (9,9), (10,7), (10,8) our value is one below the cubic cap, so the
  cubic alone does not determine them; the exactness there rests on
  the branch-and-bound below.

Searches dated 2026-12-26 located no EPAD submission and no Zenodo
record for an exact small f(n,m) table; OEIS description search found
A072567 (C4-only Zarankiewicz z(n,n;2,2), not C4+C6), and value
searches for 10,13,16,19,22 with bipartite/girth terms located no
matching sequence (hits were unrelated b-files, inspected
2026-12-26). Caveat: Yi Yu's Zenodo survey 24762577 (2026-12-02,
"Partial Results on Erdős Problems, Part V", problems 1056–1209) was
located; its landing page did not confirm whether #1080 is included,
and a targeted search found no specific #1080 note. A negative search
is not a priority proof.

## Method

Complete branch-and-bound (`solve.c`, no external solver). Row i is a
subset A_i of the m columns. No C4 iff |A_i ∩ A_j| ≤ 1 for all i ≠ j.
Given no C4, rows i,j,k span a C6 iff the three pairwise intersections
are all nonempty and not all the same single column (if all the same,
it is a star K_{1,3}, not a cycle). Row subsets are enumerated in
nondecreasing index order (subsets sorted by decreasing popcount) to
break row permutations; the bound is that each remaining row has
popcount at most the next subset's popcount. Node counts are in
`results.txt` (largest: f(10,9), 34,268,563 nodes; f(9,9),
29,471,591). Optimality rests on the correctness of `solve.c`,
cross-checked as follows:
- `verify.py` (stdlib only) checks every witness literally (edge
  count, no C4 via row-pair common columns, no C6 via all 3×3
  submatrices and cycle edge-sets), brute-forces the anchors
  f(4,4)=8 and f(5,4)=9 over all matrices (Neuwirth regime, anchors
  only, not claimed), and runs negative controls (all-ones witness,
  inflated edge count, duplicated first row — all rejected).
- `alt_verify.py` is an independent pure-Python branch-and-bound
  written from the literal cycle definitions; it re-derives 11 of the 14 entries (all except (9,9), (10,8),
  (10,9)) and compares with `results.txt`.

A piloting error is declared in ADVERSARIAL.md: an early MILP with
jointly invalid symmetry constraints gave a false f(6,6)=12; it was
discarded and no packaged value uses it.

## Files

- `solve.c` — branch-and-bound; `./solve n m [lb]` prints
  `f(n,m)=E nodes=N rows:...`. Reproduce the grid with the commands
  in ADVERSARIAL.md (about a minute total with `nice -n 10`).
- `results.txt` — the 14 exact entries with witnesses.
- `verify.py`, `alt_verify.py` — as above.
- `run.sh` — compiles `solve.c`, then runs `verify.py` and
  `alt_verify.py` (clean-copy test entry point).
- `ADVERSARIAL.md`, `SUBMISSION`, `SHA256SUMS`.

## Authorship and disclosure

Signed: David Balsa <davidbp87@gmail.com>. Publication consent: yes.
This package was produced with AI assistance (Muse Spark 1.3).
David authorised the work but did not personally check the
mathematics. No human peer review. Local package only: not published
and not emailed as of 2026-12-26.

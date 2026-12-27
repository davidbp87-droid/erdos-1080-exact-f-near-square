# Adversarial checks — publish-1080 (2026-12-26)

Claim: exact f(n,m) for the 14 near-square pairs in README/results.txt.
Finite partial only; #1080 was answered negatively by de Caen–Székely
(1992).

## Declared piloting error (discarded)

An early MILP (`/tmp/pilot_f2.py`, not packaged) jointly imposed
row-degree descending, column-degree descending, row 0 descending,
column 0 descending and x00=1. That combination is invalid (the
orderings cannot in general be achieved simultaneously) and it
falsely reported f(6,6)=12 optimal. Discarded. No packaged value uses
that formulation; f(6,6)=13 is from the branch-and-bound with a
witness verified literally.

## What could be wrong, and checks run

1. Witness contains C4/C6 or wrong edge count.
   `verify.py` (stdlib only) checks all 14 witnesses literally:
   dimensions, edge count, no C4 (row pairs share ≤1 column), no C6
   (all 3×3 submatrices, all cycle edge-sets). All pass. Negative
   controls rejected: all-ones witness, inflated edge count,
   duplicated first row. Brute-force anchors over all matrices:
   f(4,4)=8, f(5,4)=9 (Neuwirth regime; anchors only).

2. Branch-and-bound prunes the optimum.
   Attack surface: (a) row-subset characterisation — no C4 iff
   pairwise row intersections ≤1; given that, C6 on rows i,j,k iff
   the three pairwise intersections are nonempty and not all the
   same column. If all three intersections are the same single
   column c, the three rows share only c pairwise: that is a star,
   and any 6-cycle would need three distinct columns, so no C6 —
   correct. Conversely a C6 gives three distinct pairwise
   intersection columns. (b) nondecreasing subset-index order breaks
   only row permutations, which preserve f. (c) bound: remaining
   rows have popcount ≤ next subset's popcount because subsets are
   sorted by decreasing popcount and indices are nondecreasing —
   valid upper bound. (d) implementation bugs — cross-checked by
   `alt_verify.py`, an independent pure-Python branch-and-bound from
   the literal cycle definitions, re-deriving 11 of the 14 entries (all except (9,9)=22,
   (10,8)=22, (10,9)=24). Those three rest on `solve.c`
   alone plus witness checks; node counts in results.txt.
   Consistency: values are monotone in each argument across the
   grid, and every value ≤ Neuwirth's cubic cap, with equality
   exactly where README says.

3. Novelty overclaim / already-determined regime.
   All 14 pairs satisfy larger < ⌊smaller²/4⌋, outside Neuwirth's
   exact very-unbalanced regime (arXiv:2612.06440 / OEIS A397315
   adjacency declared). Eight entries equal Neuwirth's cubic cap and
   are claimed only as witness attainment; six entries
   (7,6),(8,7),(9,8),(9,9),(10,7),(10,8) lie one below the cap.
   Afzaly–McKay fixed-total-vertex tables declared. Yi Yu Zenodo
   survey 24762577 (2026-12-02, problems 1056–1209) may contain a
   #1080 note; not confirmed either way from its landing page —
   declared. OEIS value/description searches dated 2026-12-26
   located no matching sequence (A072567 is C4-only). Negative
   search ≠ priority proof.

## Reproduction

    gcc -O2 -o solve solve.c
    for p in "5 5" "6 6" "7 6" "7 7" "8 6" "8 7" "8 8" "9 7" \
             "9 8" "9 9" "10 7" "10 8" "10 9" "11 7"; do
      nice -n 10 ./solve $p
    done

(about a minute total). Clean-copy test: fresh copy, `./run.sh`
(compiles solve.c, runs verify.py + alt_verify.py); result recorded
in `batch-2026-12-26-n4.md`. Note run.sh does not rerun the full
14-entry grid; the commands above do.

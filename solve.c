/* Exact f(n,m): max edges in a bipartite graph with parts n,m and no
 * C4 or C6 (Erdos problem #1080 finite table).
 *
 * Row-subset formulation.  Row i is a subset A_i of the m columns.
 *  - No C4  <=>  |A_i cap A_j| <= 1 for all i != j.
 *  - Given no C4, a C6 on rows i,j,k exists iff the three pairwise
 *    intersections A_i cap A_j, A_j cap A_k, A_k cap A_i are all
 *    nonempty and not all the same single column (that case is a
 *    star K_{1,3}, not a cycle).
 * Rows may be permuted, so we enumerate row subsets in nondecreasing
 * index order, subsets sorted by decreasing popcount.  Bound: the
 * remaining rows each have popcount at most that of the next subset
 * considered.  This is a complete branch-and-bound: every multiset of
 * n row subsets is examined unless pruned by the bound (which only
 * cuts branches that cannot beat the incumbent) or by a C4/C6
 * violation in a prefix (which no completion can repair).
 *
 * Usage: ./solve n m [lower_bound]   (lower_bound only prunes; the
 * printed optimum is exact regardless, but a witness is printed only
 * if the optimum exceeds lower_bound... in fact best starts at
 * lower_bound and a witness is recorded whenever it is beaten, so
 * pass 0 to always get a witness.)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int n, m, NS, best;
static int subs[1024], popc[1024], chosen[64], bestch[64];
static long long nodes;

static int cmp(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    int px = __builtin_popcount((unsigned)x);
    int py = __builtin_popcount((unsigned)y);
    if (px != py) return py - px;
    return x - y;
}

static int ok(int idx, int depth) {
    int s = subs[idx];
    for (int i = 0; i < depth; i++) {
        if (__builtin_popcount((unsigned)(subs[chosen[i]] & s)) > 1)
            return 0; /* C4 */
    }
    for (int i = 0; i < depth; i++)
        for (int j = i + 1; j < depth; j++) {
            int a = subs[chosen[i]], b = subs[chosen[j]];
            int ab = a & b, bc = b & s, ca = s & a;
            if (ab && bc && ca && !(ab == bc && bc == ca))
                return 0; /* C6 */
        }
    return 1;
}

static void dfs(int start, int depth, int cur) {
    nodes++;
    if (depth == n) {
        if (cur > best) {
            best = cur;
            memcpy(bestch, chosen, sizeof(int) * (size_t)n);
        }
        return;
    }
    int rem = n - depth;
    if (cur + rem * popc[start] <= best) return;
    for (int idx = start; idx < NS; idx++) {
        if (cur + rem * popc[idx] <= best) break;
        if (!ok(idx, depth)) continue;
        chosen[depth] = idx;
        dfs(idx, depth + 1, cur + popc[idx]);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: solve n m [lb]\n"); return 2; }
    n = atoi(argv[1]); m = atoi(argv[2]);
    if (n < 1 || n > 60 || m < 1 || m > 10) {
        fprintf(stderr, "need 1<=n<=60, 1<=m<=10\n"); return 2;
    }
    NS = 1 << m;
    for (int i = 0; i < NS; i++) subs[i] = i;
    qsort(subs, (size_t)NS, sizeof(int), cmp);
    for (int i = 0; i < NS; i++)
        popc[i] = __builtin_popcount((unsigned)subs[i]);
    best = argc > 3 ? atoi(argv[3]) : 0;
    memset(bestch, 0, sizeof(bestch));
    dfs(0, 0, 0);
    printf("f(%d,%d)=%d nodes=%lld rows:", n, m, best, nodes);
    for (int i = 0; i < n; i++) {
        printf(" ");
        for (int j = m - 1; j >= 0; j--)
            printf("%d", (subs[bestch[i]] >> j) & 1);
    }
    printf("\n");
    return 0;
}

// Key-free homophonic solver for book ciphers (simulated annealing with restarts).
// Each distinct cipher number is a symbol; we search symbol -> letter maps maximising
//   S = sum_i log P4(x_i | x_{i-3..i-1})  +  lambda * sum_symbols log Pinit(letter(symbol))
// The second term is the book-cipher prior: a symbol's letter is the initial of a key word, so symbols follow the
// English word-initial distribution regardless of how often they are used.
// usage: homsolve NGRAM_BIN CIPHER_FILE RESTARTS ITERS LAMBDA SEED [NGRAM6_BIN]  -> prints best score and decode
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static float Q4[26 * 26 * 26 * 26]; static float LI[26];
// ---- 6-gram stupid-backoff model (hashed counts) ----
typedef struct { unsigned *k; unsigned *v; unsigned mask; } HT;
static HT H[7]; static double NTOT;
static void ht_put(HT *h, unsigned key, unsigned val) { unsigned i = (key * 2654435761u) & h->mask; while (h->k[i]) i = (i + 1) & h->mask; h->k[i] = key + 1; h->v[i] = val; }
static inline unsigned ht_get(const HT *h, unsigned key) { unsigned i = (key * 2654435761u) & h->mask; while (h->k[i]) { if (h->k[i] == key + 1) return h->v[i]; i = (i + 1) & h->mask; } return 0; }
static void load6(const char *path) {
    FILE *f = fopen(path, "rb");
    for (int n = 1; n <= 6; n++) {
        long long K; if (fread(&K, 8, 1, f) != 1) exit(3);
        unsigned *k = malloc(4 * K), *v = malloc(4 * K);
        if (fread(k, 4, K, f) != (size_t)K || fread(v, 4, K, f) != (size_t)K) exit(4);
        unsigned sz = 1; while (sz < 2 * K) sz <<= 1;
        H[n].k = calloc(sz, 4); H[n].v = calloc(sz, 4); H[n].mask = sz - 1;
        for (long long j = 0; j < K; j++) { ht_put(&H[n], k[j], v[j]); if (n == 1) NTOT += v[j]; }
        free(k); free(v);
    }
    fclose(f);
}
static int USE6 = 0;
// score of letter x[i] given up to 5 previous letters (stupid backoff, alpha = 0.4)
static inline float sb(const unsigned char *x, int i) {
    double pen = 0; int maxn = i + 1 < 6 ? i + 1 : 6;
    for (int n = maxn; n >= 2; n--) {
        unsigned code = 0; for (int k = i - n + 1; k <= i; k++) code = code * 26 + x[k];
        unsigned c = ht_get(&H[n], code);
        if (c) { unsigned ctx = code / 26; unsigned cc = ht_get(&H[n - 1], ctx); return (float)(pen + log((double)c / cc)); }
        pen += log(0.4);
    }
    return (float)(pen + log(ht_get(&H[1], x[i]) / NTOT + 1e-9));
}
static unsigned long long rs;
static inline unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb");
    if (fread(Q4, sizeof(float), 26 * 26 * 26 * 26, f) != 26 * 26 * 26 * 26 || fread(LI, sizeof(float), 26, f) != 26) return 2;
    fclose(f);
    int c[4096], n = 0; f = fopen(argv[2], "r");
    while (n < 4096 && fscanf(f, "%d", &c[n]) == 1) n++;
    fclose(f);
    int W = 3;
    if (argc > 7) { load6(argv[7]); USE6 = 1; W = 5; }
    int restarts = atoi(argv[3]); long iters = atol(argv[4]); double lam = atof(argv[5]); rs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)atoll(argv[6]);
    // symbols
    int sym[4096], nsym = 0, map[100000];
    memset(map, -1, sizeof(map));
    for (int i = 0; i < n; i++) { if (map[c[i]] < 0) map[c[i]] = nsym++; sym[i] = map[c[i]]; }
    // occurrence lists per symbol
    int *occ = malloc(sizeof(int) * n), *ostart = calloc(nsym + 1, sizeof(int)), *cnt = calloc(nsym, sizeof(int));
    for (int i = 0; i < n; i++) cnt[sym[i]]++;
    for (int s = 0; s < nsym; s++) ostart[s + 1] = ostart[s] + cnt[s];
    int *fill = calloc(nsym, sizeof(int));
    for (int i = 0; i < n; i++) occ[ostart[sym[i]] + fill[sym[i]]++] = i;
    unsigned char *key = malloc(nsym), *best = malloc(nsym), x[4096];
    double bestS = -1e18;
    for (int r = 0; r < restarts; r++) {
        for (int s = 0; s < nsym; s++) { // sample from initial-letter prior
            double u = urand(), acc = 0; int L = 0;
            for (L = 0; L < 25; L++) { acc += exp(LI[L]); if (u < acc) break; }
            key[s] = (unsigned char)L;
        }
        for (int i = 0; i < n; i++) x[i] = key[sym[i]];
        double S = 0;
        for (int i = 3; i < n; i++) S += USE6 ? sb(x, i) : Q4[((x[i - 3] * 26 + x[i - 2]) * 26 + x[i - 1]) * 26 + x[i]];
        for (int s = 0; s < nsym; s++) S += lam * LI[key[s]];
        double T0 = 6.0, T1 = 0.05;
        for (long it = 0; it < iters; it++) {
            double T = T0 * pow(T1 / T0, (double)it / iters);
            int s = (int)(rnd() % nsym); unsigned char old = key[s], nw = (unsigned char)(rnd() % 26);
            if (nw == old) continue;
            // delta: affected quadgrams are those containing any occurrence of s
            double d = lam * (LI[nw] - LI[old]);
            // collect affected positions (i in [p, p+3] for each occurrence p), dedupe via marking
            static int mark[4096]; static int stamp = 0; stamp++;
            double before = 0, after = 0;
            for (int k = ostart[s]; k < ostart[s + 1]; k++) {
                int p = occ[k];
                for (int i = p; i <= p + W && i < n; i++) {
                    if (i < 3 || mark[i] == stamp) continue;
                    mark[i] = stamp;
                    before += USE6 ? sb(x, i) : Q4[((x[i - 3] * 26 + x[i - 2]) * 26 + x[i - 1]) * 26 + x[i]];
                }
            }
            for (int k = ostart[s]; k < ostart[s + 1]; k++) x[occ[k]] = nw;
            stamp++;
            for (int k = ostart[s]; k < ostart[s + 1]; k++) {
                int p = occ[k];
                for (int i = p; i <= p + W && i < n; i++) {
                    if (i < 3 || mark[i] == stamp) continue;
                    mark[i] = stamp;
                    after += USE6 ? sb(x, i) : Q4[((x[i - 3] * 26 + x[i - 2]) * 26 + x[i - 1]) * 26 + x[i]];
                }
            }
            d += after - before;
            if (d >= 0 || urand() < exp(d / T)) { key[s] = nw; S += d; }
            else for (int k = ostart[s]; k < ostart[s + 1]; k++) x[occ[k]] = old;
        }
        if (S > bestS) { bestS = S; memcpy(best, key, nsym); }
    }
    double q = 0; for (int i = 0; i < n; i++) x[i] = best[sym[i]];
    for (int i = 3; i < n; i++) q += USE6 ? sb(x, i) : Q4[((x[i - 3] * 26 + x[i - 2]) * 26 + x[i - 1]) * 26 + x[i]];
    printf("%d %d %.4f %.4f ", n, nsym, bestS, q / (n - 3));
    for (int i = 0; i < n; i++) putchar('a' + x[i]);
    putchar('\n');
    return 0;
}

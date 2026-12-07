// Beale book-cipher key-text scanner.
// For a candidate text, tokenise it under one numbering convention and, for EVERY start offset o,
// decode the cipher as letter(o + c_i - 1), then score the decode with an English quadgram
// log-likelihood ratio against the word-initial letter background. Scores are reported per
// "level" T: only quadgrams whose four cipher numbers are all <= T contribute, so a key whose
// numbering drifts (miscount, OCR word split) after word T is still detected on its clean prefix.
// Within a book, each level's scores are z-normalised over all offsets (nearly all of which are
// wrong keys), giving a self-calibrating statistic.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define NLEV 4
static const int LEVELS[NLEV] = {150, 300, 600, 1 << 30};

static inline int is_alpha(unsigned char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z'); }
static inline int lower(unsigned char c) { return (c >= 'A' && c <= 'Z') ? c - 'A' : c - 'a'; }
static inline int is_space(unsigned char c) { return c == ' ' || c == '\n' || c == '\r' || c == '\t' || c == '\f' || c == '\v'; }

// conv 0: W1 whitespace tokens containing a letter, hyphenated compound = 1 word
// conv 1: W2 as W1 but '-' also separates words
// conv 2: W3 every whitespace token is a word (tokens without letters -> 255 unknown)
// conv 3: L  every letter is a unit (letter-index book cipher)
// In all conventions a hyphen at end of line followed by newline joins the broken word.
int tokenize(const unsigned char *s, int n, int conv, unsigned char *out) {
    int m = 0, i = 0;
    if (conv == 3) {
        for (i = 0; i < n; i++) if (is_alpha(s[i])) out[m++] = (unsigned char)lower(s[i]);
        return m;
    }
    while (i < n) {
        while (i < n && is_space(s[i])) i++;
        if (i >= n) break;
        int first = 255, has = 0;
        while (i < n && !is_space(s[i])) {
            unsigned char c = s[i];
            if (c == '-') {
                int j = i + 1;
                while (j < n && (s[j] == ' ' || s[j] == '\r' || s[j] == '\t')) j++;
                if (j < n && s[j] == '\n') { // line-break hyphenation: join
                    j++;
                    while (j < n && is_space(s[j])) j++;
                    i = j; continue;
                }
                if (conv == 1) { // split
                    if (has) { out[m++] = (unsigned char)first; has = 0; first = 255; }
                    i++; continue;
                }
            }
            if (!has && is_alpha(c)) { first = lower(c); has = 1; }
            i++;
        }
        if (has) out[m++] = (unsigned char)first;
        else if (conv == 2) out[m++] = 255;
    }
    return m;
}

// Null model = i.i.d. letters from the decode's own unigram distribution (add-0.5 smoothed).
// Returns 0 if fewer than 90% of positions decode to a letter (window invalid).
static float LOGC[8192];
static int logc_init = 0;
static void init_logc(void) {
    if (logc_init) return;
    for (int c = 0; c < 8192; c++) LOGC[c] = logf(c + 0.5f);
    logc_init = 1;
}
static int unigram_bg(const unsigned char *x, int nc, float *lf) {
    int cnt[27] = {0};
    for (int i = 0; i < nc; i++) cnt[x[i] < 26 ? x[i] : 26]++;
    int known = nc - cnt[26];
    if (known * 10 < nc * 9) return 0;
    float lk = logf(known + 13.0f);
    for (int k = 0; k < 26; k++) lf[k] = LOGC[cnt[k]] - lk;
    lf[26] = 0;
    return 1;
}
// 27-symbol tables (symbol 26 = unknown): value and validity
static float *Q27 = 0; static unsigned char *V27 = 0; static const float *Q27src = 0;
static void build_q27(const float *q4) {
    if (Q27src == q4) return;
    if (!Q27) { Q27 = (float *)malloc(sizeof(float) * 531441); V27 = (unsigned char *)malloc(531441); }
    for (int a = 0; a < 27; a++) for (int b = 0; b < 27; b++) for (int c = 0; c < 27; c++) for (int d = 0; d < 27; d++) {
        int i = ((a * 27 + b) * 27 + c) * 27 + d;
        int ok = a < 26 && b < 26 && c < 26 && d < 26;
        Q27[i] = ok ? q4[((a * 26 + b) * 26 + c) * 26 + d] : 0.f;
        V27[i] = (unsigned char)ok;
    }
    Q27src = q4;
}

// Score all offsets. key: tokens (0..25 or 255). cipher numbers are 1-based.
// cover: window o is valid iff o + cover <= nk.
// Outputs: top[K*4] = (z, offset, levelindex, rawscore) sorted desc by z (distinct offsets),
//          stats[NLEV*3] = (mean, sd, maxz) per level; hist[NLEV*nbins] accumulates z histograms
//          with bins of width 0.1 starting at -10.
// Returns number of windows.
int score_book(const unsigned char *key, int nk, const int *cip, int nc, int cover,
               const float *q4, const float *bg, int K, float *top, double *stats,
               long long *hist, int nbins, float *scratch_or_null) {
    (void)bg;
    int nwin = nk - cover + 1;
    if (nwin <= 0) return 0;
    init_logc(); build_q27(q4);
    int maxc = 0, minc = 1 << 30;
    for (int i = 0; i < nc; i++) { if (cip[i] > maxc) maxc = cip[i]; if (cip[i] < minc) minc = cip[i]; }
    // padded key: symbols 0..26, positions outside [0,nk) -> 26
    int padlo = minc < 1 ? 1 - minc : 0;
    unsigned char *pk = (unsigned char *)malloc((size_t)nk + padlo + maxc + 2);
    memset(pk, 26, (size_t)nk + padlo + maxc + 2);
    for (int i = 0; i < nk; i++) pk[padlo + i] = key[i] < 26 ? key[i] : 26;
    // quadgram positions grouped by level
    int *lev = (int *)malloc(sizeof(int) * nc);
    int cnt[NLEV] = {0};
    for (int i = 0; i < nc; i++) {
        lev[i] = -1;
        if (i < 3) continue;
        int mx = cip[i];
        for (int k = 1; k <= 3; k++) if (cip[i - k] > mx) mx = cip[i - k];
        for (int l = 0; l < NLEV; l++) if (mx <= LEVELS[l]) { lev[i] = l; break; }
    }
    int *qpos = (int *)malloc(sizeof(int) * nc); int nq = 0; int lend[NLEV];
    for (int l = 0; l < NLEV; l++) {
        for (int i = 3; i < nc; i++) if (lev[i] == l) qpos[nq++] = i;
        lend[l] = nq; cnt[l] = nq;
    }
    int *cofs = (int *)malloc(sizeof(int) * nc);
    for (int i = 0; i < nc; i++) cofs[i] = padlo + cip[i] - 1;
    float *sc = scratch_or_null ? scratch_or_null : (float *)malloc(sizeof(float) * (size_t)nwin * NLEV);
    unsigned char *x = (unsigned char *)malloc(nc);
    int *qi = (int *)malloc(sizeof(int) * nc);
    for (int o = 0; o < nwin; o++) {
        const unsigned char *base = pk + o;
        for (int i = 0; i < nc; i++) x[i] = base[cofs[i]];
        float lf[27];
        if (!unigram_bg(x, nc, lf)) {
            for (int l = 0; l < NLEV; l++) sc[(size_t)o * NLEV + l] = -99.f;
            continue;
        }
        for (int i = 3; i < nc; i++) qi[i] = ((x[i - 3] * 27 + x[i - 2]) * 27 + x[i - 1]) * 27 + x[i];
        double acc = 0; int an = 0, q = 0;
        for (int l = 0; l < NLEV; l++) {
            float s = 0; int n = 0;
            for (; q < lend[l]; q++) {
                int i = qpos[q], id = qi[i], v = V27[id];
                s += Q27[id] - (v ? lf[x[i]] : 0.f); n += v;
            }
            acc += s; an += n;
            sc[(size_t)o * NLEV + l] = an > 0 ? (float)(acc / an) : -99.f;
        }
    }
    free(qi); free(cofs); free(qpos); free(pk);
    // z-normalise per level
    double mean[NLEV], sd[NLEV];
    for (int l = 0; l < NLEV; l++) {
        double m = 0, m2 = 0; int k = 0;
        for (int o = 0; o < nwin; o++) {
            double v = sc[(size_t)o * NLEV + l];
            if (v < -98) continue;
            k++; double d = v - m; m += d / k; m2 += d * (v - m);
        }
        mean[l] = m; sd[l] = (k > 1 && m2 > 0) ? sqrt(m2 / (k - 1)) : 1.0;
        stats[l * 3 + 0] = m; stats[l * 3 + 1] = sd[l]; stats[l * 3 + 2] = -99;
    }
    for (int k = 0; k < K; k++) { top[k * 4] = -99; top[k * 4 + 1] = -1; top[k * 4 + 2] = -1; top[k * 4 + 3] = 0; }
    for (int o = 0; o < nwin; o++) {
        float best = -99; int bl = -1;
        for (int l = 0; l < NLEV; l++) {
            float v = sc[(size_t)o * NLEV + l];
            if (v < -98 || cnt[l] < 40) continue; // need enough quadgrams for the level
            float z = (float)((v - mean[l]) / sd[l]);
            if (z > stats[l * 3 + 2]) stats[l * 3 + 2] = z;
            if (hist) {
                int b = (int)floorf((z + 10.f) * 10.f);
                if (b < 0) b = 0;
                if (b >= nbins) b = nbins - 1;
                hist[(size_t)l * nbins + b]++;
            }
            if (z > best) { best = z; bl = l; }
        }
        if (bl < 0 || best <= top[(K - 1) * 4]) continue;
        int pos = K - 1;
        while (pos > 0 && top[(pos - 1) * 4] < best) {
            memcpy(&top[pos * 4], &top[(pos - 1) * 4], 4 * sizeof(float));
            pos--;
        }
        top[pos * 4] = best; top[pos * 4 + 1] = (float)o; top[pos * 4 + 2] = (float)bl;
        top[pos * 4 + 3] = sc[(size_t)o * NLEV + bl];
    }
    free(x); free(lev);
    if (!scratch_or_null) free(sc);
    return nwin;
}

// ---------------- Stage 2: drift-tolerant refinement ----------------
static inline int segof(int c, int segw) { return c <= 600 ? (c - 1) / segw : (600 - 1) / segw + 1 + (c - 601) / 100; }
static int nsegs(int maxc, int segw) { return segof(maxc, segw) + 1; }
// Key position of number c: o + c - 1 + delta[(c-1)/segw]. delta is built greedily in key order
// as a cumulative step function (a miscount at segment j shifts every later segment), then
// locally polished (single-segment shifts). Each accepted change must improve the total LLR by
// more than `pen` nats, limiting overfitting; the gain on wrong keys is calibrated empirically.
static double total_llr(const unsigned char *key, int nk, const int *cip, int nc, int o,
                        const int *delta, int segw, const float *q4, const float *bg,
                        unsigned char *x, int *nq) {
    for (int i = 0; i < nc; i++) {
        int p = o + cip[i] - 1 + delta[segof(cip[i], segw)];
        x[i] = (p >= 0 && p < nk) ? key[p] : 255;
    }
    double s = 0; int n = 0;
    float lf[27];
    if (!unigram_bg(x, nc, lf)) { *nq = 0; return -1e9; }
    for (int i = 3; i < nc; i++) {
        unsigned a = x[i - 3], b = x[i - 2], c = x[i - 1], d = x[i];
        if ((a | b | c | d) & 0x80) continue;
        s += q4[((a * 26 + b) * 26 + c) * 26 + d] - lf[d]; n++;
    }
    *nq = n; return s;
}
int refine_nseg(int maxc, int segw) { return nsegs(maxc, segw); }
int seg_of(int c, int segw) { return segof(c, segw); }
double refine(const unsigned char *key, int nk, const int *cip, int nc, int o, int segw, int maxshift,
              double pen, const float *q4, const float *bg, int *delta, double *meanout, int *nchanges) {
    int maxc = 0;
    for (int i = 0; i < nc; i++) if (cip[i] > maxc) maxc = cip[i];
    int nseg = nsegs(maxc, segw);
    unsigned char *x = (unsigned char *)malloc(nc);
    int *used = (int *)calloc(nseg, sizeof(int));
    int *tmp = (int *)malloc(sizeof(int) * nseg);
    for (int i = 0; i < nc; i++) used[segof(cip[i], segw)]++;
    init_logc();
    for (int j = 0; j < nseg; j++) delta[j] = 0;
    int nq, chg = 0;
    double cur = total_llr(key, nk, cip, nc, o, delta, segw, q4, bg, x, &nq);
    // pass 1: cumulative steps in key order
    for (int j = 0; j < nseg; j++) {
        if (!used[j]) continue;
        double best = cur; int bs = 0;
        for (int s = -maxshift; s <= maxshift; s++) {
            if (!s) continue;
            memcpy(tmp, delta, sizeof(int) * nseg);
            for (int k = j; k < nseg; k++) tmp[k] += s;
            double v = total_llr(key, nk, cip, nc, o, tmp, segw, q4, bg, x, &nq);
            if (v > best + pen) { best = v; bs = s; }
        }
        if (bs) { for (int k = j; k < nseg; k++) delta[k] += bs; cur = best; chg++; }
    }
    // pass 2: local single-segment polish
    for (int j = 0; j < nseg; j++) {
        if (!used[j]) continue;
        double best = cur; int bs = 0;
        for (int s = -2; s <= 2; s++) {
            if (!s) continue;
            delta[j] += s;
            double v = total_llr(key, nk, cip, nc, o, delta, segw, q4, bg, x, &nq);
            delta[j] -= s;
            if (v > best + pen) { best = v; bs = s; }
        }
        if (bs) { delta[j] += bs; cur = best; chg++; }
    }
    cur = total_llr(key, nk, cip, nc, o, delta, segw, q4, bg, x, &nq);
    *meanout = nq ? cur / nq : -99; *nchanges = chg;
    free(x); free(used); free(tmp);
    return cur;
}

// ---------------- Forward-scan fingerprint (PREREG addendum A) ----------------
// For ascending steps a->b (b>a, b-a<=G), "first occurrence" holds at offset o iff the previous word with the same
// initial as key[o+b-1] lies at or before o+a-1. prev[] is precomputed once per text, so each step costs O(1).
// Outputs as in score_book: top-K (z, off, level, F), stats per level (mean, sd, maxz).
int fingerprint_book(const unsigned char *key, int nk, const int *cip, int nc, int cover, int G,
                     int K, float *top, double *stats, int *nsteps_out) {
    int nwin = nk - cover + 1;
    if (nwin <= 0) return 0;
    int *prev = (int *)malloc(sizeof(int) * nk); int last[27];
    for (int k = 0; k < 27; k++) last[k] = -1;
    for (int p = 0; p < nk; p++) { int c = key[p] < 26 ? key[p] : 26; prev[p] = (c < 26) ? last[c] : 1 << 30; last[c] = p; }
    int *sa = (int *)malloc(sizeof(int) * nc), *sb = (int *)malloc(sizeof(int) * nc), *sl = (int *)malloc(sizeof(int) * nc);
    int ns = 0, cnt[NLEV] = {0};
    for (int i = 0; i + 1 < nc; i++) {
        int a = cip[i], b = cip[i + 1];
        if (b <= a || b - a > G) continue;
        int mx = b, l = -1;
        for (int q = 0; q < NLEV; q++) if (mx <= LEVELS[q]) { l = q; break; }
        sa[ns] = a - 1; sb[ns] = b - 1; sl[ns] = l; ns++;
        for (int q = l; q < NLEV; q++) cnt[q]++;
    }
    *nsteps_out = ns;
    float *sc = (float *)malloc(sizeof(float) * (size_t)nwin * NLEV);
    for (int o = 0; o < nwin; o++) {
        int h[NLEV] = {0};
        for (int s = 0; s < ns; s++) {
            int pb = o + sb[s];
            if (key[pb] < 26 && prev[pb] <= o + sa[s]) h[sl[s]]++;
        }
        int acc = 0;
        for (int q = 0; q < NLEV; q++) { acc += h[q]; sc[(size_t)o * NLEV + q] = cnt[q] ? (float)acc / cnt[q] : -99.f; }
    }
    double mean[NLEV], sd[NLEV];
    for (int q = 0; q < NLEV; q++) {
        double m = 0, m2 = 0; int k = 0;
        for (int o = 0; o < nwin; o++) { double v = sc[(size_t)o * NLEV + q]; if (v < -98) continue; k++; double d = v - m; m += d / k; m2 += d * (v - m); }
        mean[q] = m; sd[q] = (k > 1 && m2 > 0) ? sqrt(m2 / (k - 1)) : 1.0;
        stats[q * 3] = m; stats[q * 3 + 1] = sd[q]; stats[q * 3 + 2] = -99;
    }
    for (int k = 0; k < K; k++) { top[k * 4] = -99; top[k * 4 + 1] = -1; top[k * 4 + 2] = -1; top[k * 4 + 3] = 0; }
    for (int o = 0; o < nwin; o++) {
        float best = -99; int bl = -1;
        for (int q = 0; q < NLEV; q++) {
            float v = sc[(size_t)o * NLEV + q];
            if (v < -98 || cnt[q] < 20) continue;
            float z = (float)((v - mean[q]) / sd[q]);
            if (z > stats[q * 3 + 2]) stats[q * 3 + 2] = z;
            if (z > best) { best = z; bl = q; }
        }
        if (bl < 0 || best <= top[(K - 1) * 4]) continue;
        int pos = K - 1;
        while (pos > 0 && top[(pos - 1) * 4] < best) { memcpy(&top[pos * 4], &top[(pos - 1) * 4], 4 * sizeof(float)); pos--; }
        top[pos * 4] = best; top[pos * 4 + 1] = (float)o; top[pos * 4 + 2] = (float)bl; top[pos * 4 + 3] = sc[(size_t)o * NLEV + bl];
    }
    free(prev); free(sa); free(sb); free(sl); free(sc);
    return nwin;
}

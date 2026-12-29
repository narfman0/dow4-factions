// Squad fights on open ground, no game: the engine behind tools/sim/sim.py.
//   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o fight.so fight.c -lm
// Squads are points with single models' health; damage flows as rates. Rules from docs/game-mechanics.md section 1.
#include <math.h>
#include <string.h>

enum { KF = 10, WF = 20, MAXW = 12, MAXM = 16, MAXS = 32, NG = 12 };
// kind fields: armour, invulnerable save, ranged combat range, melee specialist, prefers melee, class (0-9), models, speed, -, -
// weapon fields: 0 type (0 ranged, 1 melee, 2 special) 1 single rate 2 area rate 3 radius 4 AP 5 min range 6 max range
//                7 enabling state (0 = always, 1 standing, 2 moving) 8 - 9 -, 10-19 efficiency per class
// globals: 0 models that share single fire, 1 radius that covers a whole squad, 2 loss of accuracy at 60 m, 3 melee reach,
//          4 seconds before the first shot, 5 fire while moving, 6 fire into melee, 7 chance-free jitter of the start (m),
//          8 how close shooters come (share of range), 9 seconds to change target, 10 weight of overkill lost, 11 -

typedef struct { int kind, side, n, tgt, melee; double x, y, hp[MAXM], full, wait, look; } Squad;

static double frand(unsigned *s) { *s = *s * 1664525u + 1013904223u; return (*s >> 8) / 16777216.0; }

static void one(const double *K, const double *W, const int *NW, const double *HP, const double *atk, const double *mel, const double *def,
                const double *G, int na, int nb, const int *kinds, double gap, double tmax, unsigned seed, double *left, double *secs)
{
    Squad q[MAXS]; int n = na + nb; const double dt = 0.125; double buf[MAXS][MAXM];
    for (int i = 0; i < n; i++) {
        Squad *s = &q[i]; int side = i >= na, k = side ? i - na : i, cnt = side ? nb : na, row = k / 4, in = cnt - row * 4 < 4 ? cnt - row * 4 : 4;
        s->kind = kinds[i]; s->side = side; s->n = (int)K[s->kind * KF + 6]; s->tgt = -1; s->melee = 0; s->look = 0; s->full = 0;
        s->x = (side ? 1 : -1) * (gap / 2 + 8.0 * row) + (frand(&seed) - .5) * G[7]; s->y = (k % 4 - (in - 1) * .5) * 8 + (frand(&seed) - .5) * G[7];
        for (int m = 0; m < s->n; m++) { s->hp[m] = HP[s->kind * MAXM + m]; s->full += s->hp[m]; }
        s->wait = G[4] * (.5 + frand(&seed));
    }
    int start[MAXS]; for (int i = 0; i < n; i++) start[i] = q[i].n;
    double t = 0;
    for (; t < tmax; t += dt) {
        int live[2] = {0, 0}; for (int i = 0; i < n; i++) if (q[i].n) live[q[i].side]++;
        if (!live[0] || !live[1]) break;
        memset(buf, 0, sizeof buf);
        for (int i = 0; i < n; i++) q[i].melee = 0;
        // who is bound in melee: anyone within reach of an enemy that wants to be there
        for (int i = 0; i < n; i++) if (q[i].n) for (int j = 0; j < n; j++) if (q[j].n && q[j].side != q[i].side) {
            double dx = q[i].x - q[j].x, dy = q[i].y - q[j].y;
            if (dx * dx + dy * dy < G[3] * G[3] && (K[q[i].kind * KF + 4] > 0 || K[q[j].kind * KF + 4] > 0)) q[i].melee = 1;
        }
        for (int i = 0; i < n; i++) {
            Squad *s = &q[i]; if (!s->n) continue;
            const double *k = K + s->kind * KF; s->look -= dt; s->wait -= dt;
            if (s->tgt < 0 || !q[s->tgt].n || s->look <= 0) {
                int old = s->tgt; double best = 1e18; s->tgt = -1;
                for (int j = 0; j < n; j++) if (q[j].n && q[j].side != s->side) {
                    double dx = q[j].x - s->x, dy = q[j].y - s->y, d = sqrt(dx * dx + dy * dy); if (j == old) d *= .7;
                    if (d < best) { best = d; s->tgt = j; }
                }
                if (old >= 0 && old != s->tgt && s->wait < G[9]) s->wait = G[9];
                s->look = 3;
            }
            Squad *e = &q[s->tgt]; const double *ek = K + e->kind * KF;
            double dx = e->x - s->x, dy = e->y - s->y, d = sqrt(dx * dx + dy * dy) + 1e-9;
            int wants = k[4] > 0; double stop = wants ? G[3] * .7 : k[2] * G[8];
            int moving = !s->melee && d > stop;
            if (moving) { double st = k[7] * dt; if (st > d - stop) st = d - stop; s->x += dx / d * st; s->y += dy / d * st; }
            if (s->wait > 0) continue;
            double share = (double)s->n / start[i]; int reach = d < G[3], alive = e->n, hasmel = 0;
            for (int w = 0; w < NW[s->kind]; w++) if (W[(s->kind * MAXW + w) * WF] == 1) hasmel = 1;
            for (int w = 0; w < NW[s->kind]; w++) {
                const double *v = W + (s->kind * MAXW + w) * WF; int type = (int)v[0]; double f = share / def[e->kind];
                if (type == 1) { if (!reach) continue; f *= mel[s->kind]; if (ek[3] > 0) f *= .7; }
                else {
                    if (s->melee && hasmel && k[5] < 4) continue;               // infantry bound in melee does not shoot
                    if (d > (v[6] > 0 ? v[6] : k[2]) + 2 || (d < v[5] && !s->melee)) continue;
                    int st = (int)v[7]; if (st && !(st & (moving ? 2 : 1))) continue;
                    f *= atk[s->kind] * (1 - G[2] * (d < 60 ? d / 60 : 1)); if (moving) f *= G[5]; if (e->melee) f *= G[6];
                }
                double red = .08 * (fmin(ek[0], 10) - fmax(v[4], 0)); double mult = 1 - (red > 0 ? red : 0);
                if (1 - ek[1] < mult) mult = 1 - ek[1]; if (mult < .1) mult = .1;
                f *= mult * v[10 + (int)ek[5]] * dt;
                if (v[1] > 0) { int sh = (int)ceil(fmin(alive, G[0] * s->n / 5.0 + 1)); for (int m = 0; m < sh; m++) buf[s->tgt][m] += v[1] * f / sh; }
                if (v[2] > 0) { double hit = 1 + (alive - 1) * fmin(1, v[3] / G[1]); int full = (int)hit; for (int m = 0; m < full; m++) buf[s->tgt][m] += v[2] * f; if (full < alive) buf[s->tgt][full] += v[2] * f * (hit - full); }
            }
        }
        for (int i = 0; i < n; i++) if (q[i].n) {
            double over = 0; int o = 0, was = q[i].n;
            for (int m = 0; m < was; m++) { double h = q[i].hp[m] - buf[i][m]; if (h > 0) q[i].hp[o++] = h; else over -= h; }
            q[i].n = o; over *= 1 - G[10];
            while (q[i].n && over > 0) { double *h = &q[i].hp[0]; if (*h > over) { *h -= over; over = 0; } else { over -= *h; memmove(h, h + 1, --q[i].n * sizeof *h); } }
        }
    }
    for (int i = 0; i < n; i++) { double h = 0; for (int m = 0; m < q[i].n; m++) h += q[i].hp[m]; left[i] += h / q[i].full; }
    *secs += t;
}

// fights: off[f]..off[f+1] into kinds, na[f] of them on the first side. left and secs come back averaged over the seeds.
void run(const double *K, const double *W, const int *NW, const double *HP, const double *atk, const double *mel, const double *def, const double *G,
         int nf, const int *off, const int *na, const int *kinds, const double *gap, double tmax, int seeds, int threads, double *left, double *secs)
{
    #pragma omp parallel for schedule(dynamic, 4) num_threads(threads)
    for (int f = 0; f < nf; f++) {
        int o = off[f], n = off[f + 1] - o; for (int i = 0; i < n; i++) left[o + i] = 0; secs[f] = 0;
        for (int s = 0; s < seeds; s++) one(K, W, NW, HP, atk, mel, def, G, na[f], n - na[f], kinds + o, gap[f], tmax, 7919u * (s + 1) + f * 104729u, left + o, secs + f);
        for (int i = 0; i < n; i++) left[o + i] /= seeds; secs[f] /= seeds;
    }
}

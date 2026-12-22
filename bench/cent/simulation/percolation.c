#include <stdio.h>
#define N 200
static int p[N * N + 2], ouvert[N * N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int racine(int x) {
    while (p[x] != x) x = p[x] = p[p[x]];
    return x;
}
void unir(int a, int b) { int r = racine(a); p[r] = racine(b); }
void ouvrir(int c) {
    ouvert[c] = 1;
    if (c < N) unir(c, N * N);
    else if (ouvert[c - N]) unir(c, c - N);
    if (c >= N * (N - 1)) unir(c, N * N + 1);
    else if (ouvert[c + N]) unir(c, c + N);
    if (c % N && ouvert[c - 1]) unir(c, c - 1);
    if (c % N != N - 1 && ouvert[c + 1]) unir(c, c + 1);
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 30; tour++) {
        int nb = 0;
        for (int i = 0; i < N * N + 2; i++) p[i] = i;
        for (int i = 0; i < N * N; i++) ouvert[i] = 0;
        while (racine(N * N) != racine(N * N + 1)) {
            int c = alea(N * N);
            if (!ouvert[c]) {
                ouvrir(c);
                nb++;
            }
        }
        s += nb;
    }
    printf("%d\n", s);
}

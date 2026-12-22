#include <stdio.h>
#define N 300
static int mur[N * N], d[N * N], f[N * N], fin;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void voir(int c, int dist) {
    if (mur[c] || d[c]) return;
    d[c] = dist;
    f[fin++] = c;
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 15; tour++) {
        int debut = 0, c = 0;
        for (int i = 0; i < N * N; i++) {
            int x = i % N, y = i / N;
            d[i] = 0;
            mur[i] = !x || !y || x == N - 1 || y == N - 1 || alea(100) < 25;
        }
        fin = 0;
        mur[N + 1] = 0;
        voir(N + 1, 1);
        while (debut < fin) {
            c = f[debut++];
            int k = d[c] + 1;
            voir(c + 1, k);
            voir(c - 1, k);
            voir(c + N, k);
            voir(c - N, k);
        }
        s += d[c];
    }
    printf("%d\n", s);
}

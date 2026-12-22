#include <stdio.h>
#define N 81
static int g[N * N];
int main(void) {
    int tours = 0, s = 0;
    g[40 * N + 40] = 20000;
    for (int bouge = 1; bouge; tours++) {
        bouge = 0;
        for (int y = 1; y < N - 1; y++)
            for (int x = 1; x < N - 1; x++) {
                int c = y * N + x;
                if (g[c] > 3) {
                    int q = g[c] / 4;
                    g[c] %= 4;
                    bouge = 1;
                    g[c + 1] += q;
                    g[c - 1] += q;
                    g[c + N] += q;
                    g[c - N] += q;
                }
            }
    }
    for (int i = 0; i < N * N; i++) s += g[i] * (i % 7);
    printf("%d\n%d\n", tours, s);
}

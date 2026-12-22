#include <stdio.h>
#define N 1000
#define INFINI 1000000000
static int poids[N][N], d[N], fait[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N * N; i++) poids[i / N][i % N] = 1 + alea(1000);
    for (int depart = 0; depart < 12; depart++) {
        for (int i = 0; i < N; i++) {
            d[i] = INFINI;
            fait[i] = 0;
        }
        d[depart] = 0;
        for (int tour = 0; tour < N; tour++) {
            int u = -1, min = INFINI;
            for (int i = 0; i < N; i++)
                if (!fait[i] && d[i] < min) {
                    min = d[i];
                    u = i;
                }
            fait[u] = 1;
            for (int i = 0; i < N; i++)
                if (min + poids[u][i] < d[i]) d[i] = min + poids[u][i];
        }
        s += d[N - 1];
    }
    printf("%d\n", s);
}

#include <stdio.h>
#define N 120
static int g[N][N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int remplir(int x, int y, int c) {
    if (x < 0 || y < 0 || x >= N || y >= N || g[y][x]) return 0;
    g[y][x] = c;
    int a = remplir(x + 1, y, c), b = remplir(x - 1, y, c);
    int h = remplir(x, y + 1, c);
    return 1 + a + b + h + remplir(x, y - 1, c);
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 40; tour++) {
        int max = 0;
        for (int i = 0; i < N * N; i++) g[i / N][i % N] = alea(100) < 35;
        for (int i = 0; i < N * N; i++) {
            int r = remplir(i % N, i / N, 2);
            if (r > max) max = r;
        }
        s += max;
    }
    printf("%d\n", s);
}

#include <stdio.h>
#define N 128
static int a[N * N], b[N * N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int cellule(int x, int y) { return a[(y + N) % N * N + (x + N) % N]; }
int main(void) {
    int s = 0;
    for (int i = 0; i < N * N; i++) a[i] = alea(100) < 30;
    for (int tour = 0; tour < 200; tour++) {
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                int v = 0;
                for (int d = -1; d < 2; d++) v += cellule(x + d, y - 1) + cellule(x + d, y + 1);
                v += cellule(x - 1, y) + cellule(x + 1, y);
                b[y * N + x] = v == 3 || (v == 2 && cellule(x, y));
            }
        for (int i = 0; i < N * N; i++) a[i] = b[i];
    }
    for (int i = 0; i < N * N; i++) s += a[i];
    printf("%d\n", s);
}

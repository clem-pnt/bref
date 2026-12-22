#include <stdio.h>
#define N 65536
static int a[2 * N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int min(int x, int y) { return x < y ? x : y; }
void changer(int i, int x) {
    a[i += N] = x;
    while (i > 1) {
        i /= 2;
        a[i] = min(a[2 * i], a[2 * i + 1]);
    }
}
int minimum(int g, int d) {
    int r = 1000000;
    for (g += N, d += N; g < d; g /= 2, d /= 2) {
        if (g % 2) r = min(r, a[g++]);
        if (d % 2) r = min(r, a[--d]);
    }
    return r;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N; i++) changer(i, alea(1000000));
    for (int i = 0; i < 200000; i++) {
        int k = alea(N);
        changer(k, alea(1000000));
        int g = alea(60000);
        s = (s + minimum(g, g + 1 + alea(5000))) % 1000003;
    }
    printf("%d\n", s);
}

#include <stdio.h>
#define N 5000
static int a[N], b[N], l[2][N + 1];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int max(int x, int y) { return x < y ? y : x; }
int main(void) {
    for (int i = 0; i < N; i++) {
        a[i] = alea(4);
        b[i] = alea(4);
    }
    for (int i = 0; i < N; i++) {
        int *c = l[i % 2], *p = l[1 - i % 2];
        for (int j = 0; j < N; j++) c[j + 1] = a[i] == b[j] ? p[j] + 1 : max(p[j + 1], c[j]);
    }
    printf("%d\n", max(l[0][N], l[1][N]));
}

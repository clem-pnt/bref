#include <stdio.h>
static int u[500000], nb[101];
#define N 500000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    for (int p = 1; p < 1000000; p *= 100) {
        for (int i = 0; i < 101; i++) nb[i] = 0;
        for (int i = 0; i < N; i++) nb[1 + t[i] / p % 100]++;
        for (int i = 1; i < 101; i++) nb[i] += nb[i - 1];
        for (int i = 0; i < N; i++) u[nb[t[i] / p % 100]++] = t[i];
        for (int i = 0; i < N; i++) t[i] = u[i];
    }
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

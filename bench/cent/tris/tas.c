#include <stdio.h>
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void descendre(int i, int fin) {
    int x = t[i];
    while (2 * i + 1 < fin) {
        int f = 2 * i + 1;
        if (f + 1 < fin && t[f] < t[f + 1]) f++;
        if (x >= t[f]) break;
        t[i] = t[f];
        i = f;
    }
    t[i] = x;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    for (int i = N / 2 - 1; i >= 0; i--) descendre(i, N);
    for (int i = N - 1; i > 0; i--) {
        int x = t[0];
        t[0] = t[i];
        t[i] = x;
        descendre(0, i);
    }
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

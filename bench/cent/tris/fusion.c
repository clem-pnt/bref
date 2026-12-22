#include <stdio.h>
#define N 300000
static int t[N], u[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void trier(int g, int d) {
    if (d - g < 2) return;
    int m = (g + d) / 2;
    trier(g, m);
    trier(m, d);
    for (int i = g, j = m, k = g; k < d; k++)
        if (j == d || (i < m && t[i] <= t[j])) u[k] = t[i++];
        else u[k] = t[j++];
    for (int k = g; k < d; k++) t[k] = u[k];
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    trier(0, N);
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

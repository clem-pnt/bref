#include <stdio.h>
#define N 300000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void trier(int g, int d) {
    if (g >= d) return;
    int p = t[(g + d) / 2], i = g, j = d;
    while (i <= j) {
        while (t[i] < p) i++;
        while (t[j] > p) j--;
        if (i <= j) {
            int x = t[i];
            t[i++] = t[j];
            t[j--] = x;
        }
    }
    trier(g, j);
    trier(i, d);
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    trier(0, N - 1);
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

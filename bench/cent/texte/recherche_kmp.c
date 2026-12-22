#include <stdio.h>
#define L 12
static int f[L];
#define N 500000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 'A' + alea(2);
    int nb = 0;
    for (int d = 0; d < 20; d++) {
        const int *m = t + d;
        for (int i = 1, k = 0; i < L; i++) {
            while (k && m[i] != m[k]) k = f[k - 1];
            f[i] = k += m[i] == m[k];
        }
        for (int i = 0, k = 0; i < N; i++) {
            while (k && t[i] != m[k]) k = f[k - 1];
            k += t[i] == m[k];
            if (k == L) {
                nb++;
                k = f[k - 1];
            }
        }
    }
    printf("%d\n", nb);
}

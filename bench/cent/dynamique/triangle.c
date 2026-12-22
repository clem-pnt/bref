#include <stdio.h>
#define N 3000
static int t[N * (N + 1) / 2];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N * (N + 1) / 2; i++) t[i] = alea(100);
    for (int l = N - 1; l > 0; l--) {
        int *haut = t + (l - 1) * l / 2, *bas = t + l * (l + 1) / 2;
        for (int i = 0; i < l; i++) haut[i] += bas[i] < bas[i + 1] ? bas[i + 1] : bas[i];
    }
    printf("%d\n", t[0]);
}

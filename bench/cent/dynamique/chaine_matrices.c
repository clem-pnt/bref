#include <stdio.h>
#define N 420
static int d[N + 1], c[N][N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i <= N; i++) d[i] = 5 + alea(50);
    for (int l = 1; l < N; l++)
        for (int i = 0; i + l < N; i++) {
            int j = i + l, min = 2000000000;
            for (int k = i; k < j; k++) {
                int x = c[i][k] + c[k + 1][j] + d[i] * d[k + 1] * d[j + 1];
                if (x < min) min = x;
            }
            c[i][j] = min;
        }
    printf("%d\n", c[0][N - 1]);
}

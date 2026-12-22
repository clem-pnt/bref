#include <stdio.h>
#define N 350
static int d[N][N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N * N; i++) d[i / N][i % N] = 1 + alea(10000);
    for (int k = 0; k < N; k++)
        for (int i = 0; i < N; i++) {
            int a = d[i][k];
            for (int j = 0; j < N; j++)
                if (a + d[k][j] < d[i][j]) d[i][j] = a + d[k][j];
        }
    for (int i = 0; i < N * N; i++) s += d[i / N][i % N];
    printf("%d\n", s);
}

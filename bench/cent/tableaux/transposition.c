#include <stdio.h>
#define N 500
static int m[N][N];
int main(void) {
    for (int i = 0; i < N * N; i++) m[i / N][i % N] = i;
    for (int tour = 0; tour < 201; tour++)
        for (int i = 0; i < N; i++)
            for (int j = i + 1; j < N; j++) {
                int x = m[i][j];
                m[i][j] = m[j][i];
                m[j][i] = x;
            }
    printf("%d\n%d\n", m[0][1], m[7][0]);
}

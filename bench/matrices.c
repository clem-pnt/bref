#include <stdio.h>
#define N 200
static int a[N * N], b[N * N], c[N * N];
int main(void) {
    int s = 0;
    for (int i = 0; i < N * N; i++) {
        a[i] = i % 7;
        b[i] = i % 11;
    }
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            s = 0;
            for (int k = 0; k < N; k++) s += a[i * N + k] * b[k * N + j];
            c[i * N + j] = s;
        }
    s = 0;
    for (int i = 0; i < N * N; i++) s += c[i];
    printf("%d\n", s);
}

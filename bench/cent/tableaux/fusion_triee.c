#include <stdio.h>
#define N 100000
static int a[N], b[N], c[2 * N];
int main(void) {
    for (int i = 0; i < N; i++) {
        a[i] = i * 3;
        b[i] = i * 2 + i % 2;
    }
    for (int tour = 0; tour < 60; tour++)
        for (int i = 0, j = 0, k = 0; k < 2 * N; k++)
            if (j == N || (i < N && a[i] < b[j])) c[k] = a[i++];
            else c[k] = b[j++];
    printf("%d\n%d\n", c[100000], c[199999]);
}

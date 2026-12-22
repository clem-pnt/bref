#include <stdio.h>
#define N 200
static int a[N * N], b[N * N];
void etape(const int *de, int *vers) {
    for (int y = 1; y < N - 1; y++)
        for (int x = 1; x < N - 1; x++) {
            int c = y * N + x;
            vers[c] = (de[c - 1] + de[c + 1] + de[c - N] + de[c + N]) / 4;
        }
}
int main(void) {
    for (int i = 0; i < N; i++) a[i] = b[i] = 1000000;
    for (int tour = 0; tour < 250; tour++) {
        etape(a, b);
        etape(b, a);
    }
    printf("%d\n%d\n", a[20 * N + 100], a[5 * N + 7]);
}

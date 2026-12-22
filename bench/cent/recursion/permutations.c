#include <stdio.h>
#define N 10
static int t[N], nb;
void echange(int i, int j) { int x = t[i]; t[i] = t[j]; t[j] = x; }
void permute(int k) {
    if (k == N) {
        if (t[0] < t[8]) nb += t[4];
        return;
    }
    for (int i = k; i < N; i++) {
        echange(k, i);
        permute(k + 1);
        echange(k, i);
    }
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = i;
    permute(0);
    printf("%d\n", nb);
}

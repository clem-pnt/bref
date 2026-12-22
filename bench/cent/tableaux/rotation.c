#include <stdio.h>
#define N 100000
static int t[N];
void retourner(int i, int j) {
    for (; i < j; i++, j--) {
        int x = t[i];
        t[i] = t[j];
        t[j] = x;
    }
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = i;
    for (int k = 1; k < 200; k++) {
        retourner(0, k - 1);
        retourner(k, N - 1);
        retourner(0, N - 1);
    }
    printf("%d\n%d\n", t[0], t[777]);
}

#include <stdio.h>
#define N 300000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 'A' + alea(3);
    int nb = 0;
    for (int m = 0; m < 30; m++)
        for (int i = 100; i < N - 12; i++) {
            int k = 0;
            while (k < 12 && t[i + k] == t[m + k]) k++;
            nb += k > 6;
        }
    printf("%d\n", nb);
}

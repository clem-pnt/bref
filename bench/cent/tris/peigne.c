#include <stdio.h>
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    int pas = N, fini = 0;
    while (!fini) {
        pas = pas * 10 / 13;
        fini = 0;
        if (pas < 2) pas = fini = 1;
        for (int i = 0; i + pas < N; i++)
            if (t[i + pas] < t[i]) {
                int x = t[i];
                t[i] = t[i + pas];
                t[i + pas] = x;
                fini = 0;
            }
    }
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

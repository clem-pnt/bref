#include <stdio.h>
#define N 100000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int chercher(int x) {
    int a = 0, b = N;
    while (a < b) {
        int m = (a + b) / 2;
        if (t[m] < x) a = m + 1;
        else b = m;
    }
    return a;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N; i++) t[i] = i * 3;
    for (int i = 0; i < 500000; i++) s = (s + chercher(alea(300000))) % 1000003;
    printf("%d\n", s);
}

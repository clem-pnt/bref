#include <stdio.h>
#define N 100000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int coder(int c, int k) { return 'A' <= c && c <= 'Z' ? 'A' + (c - 'A' + k) % 26 : c; }
int main(void) {
    for (int i = 0; i < N; i++) {
        int c = alea(30);
        t[i] = c < 26 ? 'A' + c : ' ';
    }
    for (int k = 1; k < 200; k++)
        for (int i = 0; i < N; i++) t[i] = coder(t[i], k);
    for (int i = 0; i < 60; i++) putchar(t[i]);
    putchar('\n');
}

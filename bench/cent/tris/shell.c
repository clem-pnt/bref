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
    for (int pas = N / 2; pas; pas /= 2)
        for (int i = pas; i < N; i++) {
            int x = t[i], j = i;
            for (; j >= pas && t[j - pas] > x; j -= pas) t[j] = t[j - pas];
            t[j] = x;
        }
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

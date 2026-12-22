#include <stdio.h>
#define N 200000
static int pere[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int racine(int x) {
    while (pere[x] != x) x = pere[x] = pere[pere[x]];
    return x;
}
int main(void) {
    int total = 0;
    for (int tour = 0; tour < 4; tour++) {
        int nb = N;
        for (int i = 0; i < N; i++) pere[i] = i;
        for (int i = 0; i < 200000; i++) {
            int a = racine(alea(N)), b = racine(alea(N));
            if (a != b) {
                pere[a] = b;
                nb--;
            }
        }
        total += nb;
    }
    printf("%d\n", total);
}

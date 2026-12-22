#include <stdio.h>
#define N 100001
static int f[N], pas[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void ajouter(int i, int x) { for (; i < N; i += pas[i]) f[i] += x; }
int somme(int i) {
    int s = 0;
    for (; i; i -= pas[i]) s += f[i];
    return s;
}
int main(void) {
    int s = 0;
    for (int i = 1; i < N; i++) {
        int p = 1;
        while (i % (2 * p) == 0) p *= 2;
        pas[i] = p;
    }
    for (int i = 0; i < 500000; i++) {
        int k = 1 + alea(100000);
        ajouter(k, alea(10));
        s = (s + somme(1 + alea(100000))) % 1000003;
    }
    printf("%d\n", s);
}

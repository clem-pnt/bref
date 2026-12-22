#include <stdio.h>
#define N 2000
#define M 20000
struct arete { int de, vers, poids; };
static struct arete a[M];
static int d[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < M; i++) {
        a[i].de = alea(N);
        a[i].vers = alea(N);
        a[i].poids = 1 + alea(100);
    }
    for (int depart = 0; depart < 60; depart++) {
        for (int i = 0; i < N; i++) d[i] = 1000000;
        d[depart] = 0;
        for (int change = 1; change;) {
            change = 0;
            for (int i = 0; i < M; i++) {
                int x = d[a[i].de] + a[i].poids;
                if (x < d[a[i].vers]) {
                    d[a[i].vers] = x;
                    change = 1;
                }
            }
        }
        s += d[1999];
    }
    printf("%d\n", s);
}

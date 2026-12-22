#include <stdio.h>
#define N 50000
#define M 100000
static int tete[N], suiv[M + 1], vers[M + 1], vu[N], p[M + 1];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int i = 1; i <= M; i++) {
        int a = alea(N);
        vers[i] = alea(N);
        suiv[i] = tete[a];
        tete[a] = i;
    }
    for (int tour = 1; tour < 12; tour++) {
        int h = 1, nb = 0;
        p[0] = tour * 37;
        while (h) {
            int c = p[--h];
            if (vu[c] == tour) continue;
            vu[c] = tour;
            nb++;
            for (int a = tete[c]; a; a = suiv[a])
                if (vu[vers[a]] != tour) p[h++] = vers[a];
        }
        s += nb;
    }
    printf("%d\n", s);
}

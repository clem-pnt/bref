#include <stdio.h>
#define N 10000
static int etat[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 8; tour++) {
        int malades = 1, jours = 0;
        for (int i = 0; i < N; i++) etat[i] = 0;
        etat[0] = 8;
        for (; malades && jours < 200; jours++)
            for (int i = 0; i < N; i++)
                if (etat[i] > 1) {
                    int c = alea(N);
                    if (!etat[c] && alea(10) < 4) {
                        etat[c] = 8;
                        malades++;
                    }
                    if (--etat[i] == 1) malades--;
                }
        for (int i = 0; i < N; i++) s += !etat[i];
        s += jours;
    }
    printf("%d\n", s);
}

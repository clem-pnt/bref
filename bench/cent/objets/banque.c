#include <stdio.h>
#define N 1000
struct compte { int solde, ops, refus; };
static struct compte c[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int virer(struct compte *de, struct compte *vers, int montant) {
    if (de->solde < montant) {
        de->refus++;
        return 0;
    }
    de->solde -= montant;
    vers->solde += montant;
    de->ops++;
    return 1;
}
int main(void) {
    int ok = 0, max = 0, total = 0, r = 0;
    for (int i = 0; i < N; i++) c[i].solde = 1000;
    for (int i = 0; i < 1500000; i++) {
        int de = alea(N), vers = alea(N);
        ok += virer(&c[de], &c[vers], 1 + alea(900));
    }
    for (int i = 0; i < N; i++) {
        total += c[i].solde;
        r += c[i].refus;
        if (c[max].ops < c[i].ops) max = i;
    }
    printf("%d\n%d\n%d\n%d\n", ok, r, total, max);
}

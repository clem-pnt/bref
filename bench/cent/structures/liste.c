#include <stdio.h>
#define N 8000
struct maillon { int val; struct maillon *suiv; };
static struct maillon m[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0, k = 1;
    for (int i = 1; i < N; i++) {
        int x = alea(100000);
        struct maillon *p = m;
        while (p->suiv && p->suiv->val < x) p = p->suiv;
        m[i].val = x;
        m[i].suiv = p->suiv;
        p->suiv = &m[i];
    }
    for (struct maillon *p = m->suiv; p; p = p->suiv) s = (s + k++ * (p->val % 1000)) % 1000003;
    printf("%d\n", s);
}

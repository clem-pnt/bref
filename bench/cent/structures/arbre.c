#include <stdio.h>
#define N 100000
struct noeud { int cle; struct noeud *gauche, *droite; };
static struct noeud n[N];
static int nb = 1;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int inserer(int x) {
    struct noeud *p = n;
    while (1) {
        if (p->cle == x) return 0;
        struct noeud **q = x < p->cle ? &p->gauche : &p->droite;
        if (!*q) {
            *q = &n[nb];
            break;
        }
        p = *q;
    }
    n[nb++].cle = x;
    return 1;
}
int hauteur(const struct noeud *p) {
    int a = p->gauche ? hauteur(p->gauche) : 0, b = p->droite ? hauteur(p->droite) : 0;
    return 1 + (a < b ? b : a);
}
int main(void) {
    n[0].cle = 500000;
    for (int i = 1; i < N; i++) inserer(alea(1000000));
    printf("%d\n%d\n", nb, hauteur(n));
}

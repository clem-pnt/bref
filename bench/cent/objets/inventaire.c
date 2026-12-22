#include <stdio.h>
#define N 500
struct article { int stock, prix, vendus; };
static struct article a[N];
static int caisse;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void vendre(struct article *p, int q) {
    if (p->stock < q) q = p->stock;
    p->stock -= q;
    p->vendus += q;
    caisse = (caisse + q * p->prix) % 1000003;
    if (p->stock < 10) p->stock += 100;
}
int main(void) {
    for (int i = 0; i < N; i++) {
        a[i].stock = 50;
        a[i].prix = 1 + alea(99);
    }
    for (int i = 0; i < 2000000; i++) {
        int k = alea(N);
        vendre(&a[k], 1 + alea(20));
    }
    printf("%d\n%d\n", caisse, a[42].vendus);
}

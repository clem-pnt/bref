#include <stdio.h>
#define MAX 1024
static int f[MAX], tete, nb;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void entrer(int x) { f[(tete + nb++) % MAX] = x; }
int sortir(void) {
    int x = f[tete];
    tete = (tete + 1) % MAX;
    nb--;
    return x;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < 3000000; i++)
        if (!nb || (nb < MAX && alea(2) < 1)) entrer(i);
        else s = (s + sortir()) % 1000003;
    printf("%d\n%d\n", s, nb);
}

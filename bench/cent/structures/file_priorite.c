#include <stdio.h>
#define MAX 100000
static int t[MAX], nb;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void ajouter(int x) {
    int i = nb++;
    for (; i && x < t[(i - 1) / 2]; i = (i - 1) / 2) t[i] = t[(i - 1) / 2];
    t[i] = x;
}
int retirer(void) {
    int min = t[0], x = t[--nb], i = 0;
    while (2 * i + 1 < nb) {
        int f = 2 * i + 1;
        if (f + 1 < nb && t[f + 1] < t[f]) f++;
        if (t[f] >= x) break;
        t[i] = t[f];
        i = f;
    }
    t[i] = x;
    return min;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < 50000; i++) ajouter(alea(1000000));
    for (int i = 0; i < 200000; i++) {
        int x = retirer();
        s = (s + x) % 1000003;
        ajouter(x + alea(10000));
    }
    printf("%d\n", s);
}

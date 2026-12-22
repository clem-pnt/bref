#include <stdio.h>
static int c[32];
int ecrire(int n, int base) {
    int k = 0;
    for (; n; n /= base) c[k++] = n % base;
    return k;
}
int lire(int k, int base) {
    int n = 0;
    while (k) n = n * base + c[--k];
    return n;
}
int main(void) {
    int s = 0;
    for (int i = 1; i < 40000; i++)
        for (int b = 2; b < 17; b++) {
            int l = ecrire(i * 50000, b);
            s = (s + l + lire(l, b) % 1000) % 1000003;
        }
    printf("%d\n", s);
}

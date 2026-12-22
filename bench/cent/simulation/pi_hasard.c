#include <stdio.h>
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int nb = 0;
    for (int i = 0; i < 3000000; i++) {
        int a = alea(10000), b = alea(10000);
        nb += a * a + b * b < 100000000;
    }
    printf("%d\n", nb);
}

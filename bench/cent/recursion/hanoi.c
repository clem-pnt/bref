#include <stdio.h>
static int nb, tour[4];
void deplacer(int n, int a, int b, int c) {
    if (n) {
        deplacer(n - 1, a, c, b);
        tour[a]--;
        tour[b]++;
        nb++;
        deplacer(n - 1, c, b, a);
    }
}
int main(void) {
    tour[1] = 23;
    deplacer(23, 1, 2, 3);
    printf("%d\n%d\n", nb, tour[2]);
}

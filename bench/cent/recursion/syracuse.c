#include <stdio.h>
int longueur(int n) {
    if (n == 1) return 1;
    if (n % 2) return 1 + longueur(3 * n + 1);
    return 1 + longueur(n / 2);
}
int main(void) {
    int s = 0;
    for (int i = 1; i < 110000; i++) s += longueur(i);
    printf("%d\n", s);
}

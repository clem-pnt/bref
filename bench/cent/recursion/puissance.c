#include <stdio.h>
#define M 10007
int puissance(int a, int n) {
    if (!n) return 1;
    int r = puissance(a, n / 2);
    r = r * r % M;
    return n % 2 ? r * a % M : r;
}
int main(void) {
    int s = 0;
    for (int i = 1; i < 400000; i++) s = (s + puissance(i % M, i)) % M;
    printf("%d\n", s);
}

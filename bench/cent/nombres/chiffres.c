#include <stdio.h>
int somme(int n) {
    int s = 0;
    for (; n; n /= 10) s += n % 10;
    return s;
}
int main(void) {
    int nb = 0;
    for (int i = 1; i < 2000000; i++)
        if (i % somme(i) == 0) nb++;
    printf("%d\n", nb);
}

#include <stdio.h>
int racine(int n) {
    if (n < 2) return n;
    int x = n, y = (n + 1) / 2;
    while (y < x) {
        x = y;
        y = (x + n / x) / 2;
    }
    return x;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < 400000; i++) s = (s + racine(i * 1000)) % 1000003;
    printf("%d\n", s);
}

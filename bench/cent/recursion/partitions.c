#include <stdio.h>
int p(int n, int m) {
    if (!n) return 1;
    if (n < 0 || !m) return 0;
    return p(n, m - 1) + p(n - m, m);
}
int main(void) { printf("%d\n", p(75, 75)); }

#include <stdio.h>
int a(int m, int n) {
    if (!m) return n + 1;
    if (!n) return a(m - 1, 1);
    return a(m - 1, a(m, n - 1));
}
int main(void) { printf("%d\n", a(3, 10)); }

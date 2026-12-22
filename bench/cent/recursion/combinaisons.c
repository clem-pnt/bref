#include <stdio.h>
int comb(int n, int k) {
    if (!k || n == k) return 1;
    return comb(n - 1, k - 1) + comb(n - 1, k);
}
int main(void) { printf("%d\n", comb(27, 12)); }

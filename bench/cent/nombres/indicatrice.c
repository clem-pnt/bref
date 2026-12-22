#include <stdio.h>
int phi(int n) {
    int r = n;
    for (int p = 2; p * p <= n; p++)
        if (n % p == 0) {
            while (n % p == 0) n /= p;
            r -= r / p;
        }
    if (n > 1) r -= r / n;
    return r;
}
int main(void) {
    int s = 0;
    for (int i = 1; i < 80000; i++) s = (s + phi(i)) % 1000003;
    printf("%d\n", s);
}

#include <stdio.h>
#define N 300000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 'A' + alea(26);
    int a = 1, b = 0;
    for (int tour = 0; tour < 20; tour++)
        for (int i = 0; i < N; i++) {
            a = (a + t[i]) % 65521;
            b = (b + a) % 65521;
        }
    printf("%d\n%d\n", a, b);
}

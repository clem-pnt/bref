#include <stdio.h>
#define N 600
#define CAP 50000
static int p[N], v[N], m[CAP + 1];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) {
        p[i] = 1 + alea(1000);
        v[i] = 1 + alea(1000);
    }
    for (int i = 0; i < N; i++)
        for (int c = CAP; c >= p[i]; c--) {
            int x = m[c - p[i]] + v[i];
            if (x > m[c]) m[c] = x;
        }
    printf("%d\n", m[CAP]);
}

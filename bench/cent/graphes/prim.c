#include <stdio.h>
#define N 3000
static int x_[N], y_[N], d[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int absolu(int v) { return v < 0 ? -v : v; }
int main(void) {
    int s = 0, c = 0;
    for (int i = 0; i < N; i++) {
        x_[i] = alea(10000);
        y_[i] = alea(10000);
        d[i] = 1000000;
    }
    for (int tour = 1; tour < N; tour++) {
        int min = 1000000, suite = 0;
        d[c] = 0;
        for (int i = 0; i < N; i++)
            if (d[i]) {
                int l = 1 + absolu(x_[i] - x_[c]) + absolu(y_[i] - y_[c]);
                if (l < d[i]) d[i] = l;
                if (d[i] < min) {
                    min = d[i];
                    suite = i;
                }
            }
        s += min;
        c = suite;
    }
    printf("%d\n", s);
}

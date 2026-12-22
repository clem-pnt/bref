#include <stdio.h>
#define N 5000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int etendre(int g, int d) {
    while (g >= 0 && d < N && t[g] == t[d]) {
        g--;
        d++;
    }
    return d - g - 1;
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 200; tour++) {
        int max = 0;
        for (int i = 0; i < N; i++) t[i] = alea(20) > 0;
        for (int i = 0; i < N; i++) {
            int a = etendre(i, i), b = etendre(i, i + 1);
            if (a > max) max = a;
            if (b > max) max = b;
        }
        s += max;
    }
    printf("%d\n", s);
}

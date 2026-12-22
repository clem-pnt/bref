#include <stdio.h>
#define N 1000
static int g[N * N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int tour = 0; tour < 4; tour++) {
        for (int i = 0; i < N * N; i++)
            if (alea(100) < 10) g[i] = 0;
            else if (!i) g[i] = 1;
            else {
                int v = i % N ? g[i - 1] : 0;
                if (i >= N) v += g[i - N];
                g[i] = v % 1000003;
            }
        s += g[N * N - 1];
    }
    printf("%d\n", s);
}

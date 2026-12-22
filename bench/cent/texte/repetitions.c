#include <stdio.h>
static int r[400000];
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 'A' + alea(2);
    int s = 0;
    for (int tour = 0; tour < 40; tour++) {
        int k = 0;
        for (int i = tour; i < N;) {
            int c = t[i], l = 1;
            while (i + l < N && t[i + l] == c) l++;
            r[k++] = l;
            r[k++] = c;
            i += l;
        }
        s += k + r[k - 2];
    }
    printf("%d\n", s);
}

#include <stdio.h>
#define N 6000
static int t[N], l[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int max = 0;
    for (int i = 0; i < N; i++) {
        int m = 0;
        t[i] = alea(100000);
        for (int j = 0; j < i; j++)
            if (t[j] < t[i] && m < l[j]) m = l[j];
        l[i] = m + 1;
        if (l[i] > max) max = l[i];
    }
    printf("%d\n", max);
}

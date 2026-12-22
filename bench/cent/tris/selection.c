#include <stdio.h>
#define N 6000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    for (int i = 0; i < N; i++) {
        int min = i;
        for (int j = i + 1; j < N; j++)
            if (t[j] < t[min]) min = j;
        int x = t[i];
        t[i] = t[min];
        t[min] = x;
    }
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

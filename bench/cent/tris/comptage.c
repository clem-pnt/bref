#include <stdio.h>
#define MAX 1000
static int nb[MAX];
#define N 2000000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = alea(1000000);
    int k = 0;
    for (int i = 0; i < N; i++) nb[t[i] % MAX]++;
    for (int i = 0; i < MAX; i++)
        for (int j = nb[i]; j; j--) t[k++] = i;
    int s = 0;
    for (int i = 1; i < N; i++) {
        if (t[i] < t[i - 1]) return 1;
        s = (s * 31 + t[i]) % 1000003;
    }
    printf("%d\n", s);
}

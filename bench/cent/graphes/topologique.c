#include <stdio.h>
#define N 50000
#define M 300000
static int tete[N], suiv[M + 1], vers[M + 1], deg[N], f[N], l[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int fin = 0, max = 0;
    for (int i = 1; i <= M; i++) {
        int a = alea(N - 1), b = a + 1 + alea(N - 1 - a);
        vers[i] = b;
        suiv[i] = tete[a];
        tete[a] = i;
        deg[b]++;
    }
    for (int i = 0; i < N; i++)
        if (!deg[i]) f[fin++] = i;
    for (int i = 0; i < fin; i++) {
        int c = f[i];
        if (l[c] > max) max = l[c];
        for (int a = tete[c]; a; a = suiv[a]) {
            int b = vers[a];
            if (l[b] <= l[c]) l[b] = l[c] + 1;
            if (!--deg[b]) f[fin++] = b;
        }
    }
    printf("%d\n%d\n", fin, max);
}

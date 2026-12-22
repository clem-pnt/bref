#include <stdio.h>
#define N 12
static int col[N], da[2 * N], db[2 * N];
int poser(int l) {
    if (l == N) return 1;
    int nb = 0;
    for (int c = 0; c < N; c++)
        if (!(col[c] || da[l + c] || db[l - c + N])) {
            col[c] = da[l + c] = db[l - c + N] = 1;
            nb += poser(l + 1);
            col[c] = da[l + c] = db[l - c + N] = 0;
        }
    return nb;
}
int main(void) { printf("%d\n", poser(0)); }

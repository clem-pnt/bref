#include <stdio.h>
#define N 256
static int g[N][N];
int main(void) {
    int x = 128, y = 128, dx = 0, dy = 1, s = 0;
    for (int i = 0; i < 5000000; i++) {
        int t = dx;
        if (g[y][x]) { dx = dy; dy = -t; }
        else { dx = -dy; dy = t; }
        g[y][x] = !g[y][x];
        x = (x + dx + N) % N;
        y = (y + dy + N) % N;
    }
    for (int i = 0; i < N * N; i++) s += g[i / N][i % N];
    printf("%d\n%d\n%d\n", s, x, y);
}

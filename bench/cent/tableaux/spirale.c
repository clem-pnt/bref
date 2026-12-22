#include <stdio.h>
#define N 300
static int m[N][N];
int main(void) {
    for (int tour = 0; tour < 300; tour++) {
        int h = 0, b = N - 1, g = 0, d = N - 1, v = tour;
        while (h <= b && g <= d) {
            for (int i = g; i <= d; i++) m[h][i] = v++;
            h++;
            for (int i = h; i <= b; i++) m[i][d] = v++;
            d--;
            if (h <= b) {
                for (int i = d; i >= g; i--) m[b][i] = v++;
                b--;
            }
            if (g <= d) {
                for (int i = b; i >= h; i--) m[i][g] = v++;
                g++;
            }
        }
    }
    printf("%d\n%d\n", m[150][149], m[10][200]);
}

#include <stdio.h>
#define L 600
#define H 400
#define UN 4096 /* virgule fixe */
int point(int a, int b) {
    int x = 0, y = 0, n = 0;
    while (n < 200 && x * x + y * y < 4 * UN * UN) {
        int z = (x * x - y * y) / UN + a;
        y = 2 * x * y / UN + b;
        x = z;
        n++;
    }
    return n;
}
int main(void) {
    int s = 0;
    for (int j = 0; j < H; j++)
        for (int i = 0; i < L; i++) s += point(i * (3 * UN) / L - 2 * UN, j * (2 * UN) / H - UN);
    printf("%d\n", s);
}

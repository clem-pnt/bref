#include <stdio.h>
#define N 3000
struct forme { int (*aire)(const struct forme *); int a, b; };
static struct forme f[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int rectangle(const struct forme *f) { return f->a * f->b; }
int triangle(const struct forme *f) { return f->a * f->b / 2; }
int disque(const struct forme *f) { return 355 * (f->a * f->a) / 113; }
int main(void) {
    int (*genres[])(const struct forme *) = {rectangle, triangle, disque};
    int s = 0;
    for (int i = 0; i < N; i++) {
        f[i].aire = genres[alea(3)];
        f[i].a = 1 + alea(100);
        f[i].b = 1 + alea(100);
    }
    for (int tour = 0; tour < 1000; tour++)
        for (int i = 0; i < N; i++) s = (s + f[i].aire(&f[i])) % 1000003;
    printf("%d\n", s);
}

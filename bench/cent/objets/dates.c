#include <stdio.h>
struct date { int j, m, a; };
int bissextile(int a) { return a % 4 == 0 && (a % 100 || a % 400 == 0); }
int duree(int m, int a) {
    if (m == 2) return 28 + bissextile(a);
    return m == 4 || m == 6 || m == 9 || m == 11 ? 30 : 31;
}
void lendemain(struct date *d) {
    if (++d->j > duree(d->m, d->a)) {
        d->j = 1;
        if (++d->m == 13) {
            d->m = 1;
            d->a++;
        }
    }
}
int main(void) {
    struct date d = {1, 1, 1900};
    int vendredis = 0, semaine = 0;
    for (int i = 0; i < 9000000; i++) {
        if (d.j == 13 && semaine == 4) vendredis++;
        lendemain(&d);
        semaine = (semaine + 1) % 7;
    }
    printf("%d\n%d\n%d\n%d\n", vendredis, d.j, d.m, d.a);
}

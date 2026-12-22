#include <stdio.h>
#define N 5000
struct rect { int x, y, l, h; };
static struct rect r[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int touche(const struct rect *a, const struct rect *b) {
    return a->x < b->x + b->l && b->x < a->x + a->l && a->y < b->y + b->h && b->y < a->y + a->h;
}
int main(void) {
    int nb = 0;
    for (int i = 0; i < N; i++) {
        r[i].x = alea(1000);
        r[i].y = alea(1000);
        r[i].l = 1 + alea(60);
        r[i].h = 1 + alea(60);
    }
    for (int i = 0; i < N; i++)
        for (int j = i + 1; j < N; j++) nb += touche(&r[i], &r[j]);
    printf("%d\n", nb);
}

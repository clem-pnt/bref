#include <stdio.h>
#define N 1000
struct particule { int x, y, vx, vy; };
static struct particule p[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void avancer(struct particule *q) {
    q->x += q->vx;
    q->y += q->vy;
    if (q->x < 0 || q->x > 9999) { q->vx = -q->vx; q->x += 2 * q->vx; }
    if (q->y < 0 || q->y > 9999) { q->vy = -q->vy; q->y += 2 * q->vy; }
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N; i++) {
        p[i].x = alea(10000);
        p[i].y = alea(10000);
        p[i].vx = alea(41) - 20;
        p[i].vy = alea(41) - 20;
    }
    for (int tour = 0; tour < 12000; tour++)
        for (int i = 0; i < N; i++) avancer(&p[i]);
    for (int i = 0; i < N; i++) s += p[i].x - p[i].y;
    printf("%d\n", s);
}

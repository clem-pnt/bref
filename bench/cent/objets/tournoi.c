#include <stdio.h>
#define N 256
struct joueur { int niveau, points, joues; };
static struct joueur p[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void match(struct joueur *a, struct joueur *b) {
    a->joues++;
    b->joues++;
    int gain = 16 - (a->points - b->points) / 25;
    if (gain < 1) gain = 1;
    else if (gain > 31) gain = 31;
    if (alea(a->niveau + b->niveau) < a->niveau) {
        a->points += gain;
        b->points -= gain;
    } else {
        a->points -= 32 - gain;
        b->points += 32 - gain;
    }
}
int main(void) {
    for (int i = 0; i < N; i++) p[i] = (struct joueur){10 + i, 1000, 0};
    for (int tour = 0; tour < 90; tour++)
        for (int i = 0; i < N; i++)
            for (int j = i + 1; j < N; j++) match(&p[i], &p[j]);
    printf("%d\n%d\n%d\n", p[0].points, p[255].points, p[7].joues);
}

#include <stdio.h>
#define N 6000
struct vecteur { int x, y, z; };
static struct vecteur v[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int scalaire(struct vecteur a, struct vecteur b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
int main(void) {
    int nb = 0;
    for (int i = 0; i < N; i++) {
        v[i].x = alea(201) - 100;
        v[i].y = alea(201) - 100;
        v[i].z = alea(201) - 100;
    }
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            if (scalaire(v[i], v[j]) > 0) nb++;
    printf("%d\n", nb);
}

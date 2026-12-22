#include <stdio.h>
#define N 1500
static int lien[N][N], couleur[N], prise[N + 1];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int max = 0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < i; j++) lien[i][j] = lien[j][i] = alea(100) < 20;
    for (int i = 0; i < N; i++) {
        int k = 1;
        for (int j = 0; j < i; j++)
            if (lien[i][j]) prise[couleur[j]] = i + 1;
        while (prise[k] == i + 1) k++;
        couleur[i] = k;
        if (k > max) max = k;
    }
    printf("%d\n", max);
}

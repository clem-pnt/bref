#include <stdio.h>
#define N 25
static int t[N];
int compter(int i, int reste) {
    if (!reste) return 1;
    if (i == N || reste < 0) return 0;
    return compter(i + 1, reste) + compter(i + 1, reste - t[i]);
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 5 + i * 37 % 23;
    printf("%d\n", compter(0, 180));
}

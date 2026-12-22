#include <stdio.h>
#define N 200000
static int suiv[N];
int main(void) {
    int p = N - 1;
    for (int i = 0; i < N; i++) suiv[i] = (i + 1) % N;
    for (int reste = N; reste > 1; reste--) {
        for (int k = 1; k < 50; k++) p = suiv[p];
        suiv[p] = suiv[suiv[p]];
    }
    printf("%d\n", p);
}

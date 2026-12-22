#include <stdio.h>
#define N 6000
static int a[N], b[N], ligne[N + 1];
int min(int x, int y) { return x < y ? x : y; }
int distance(int *a, int *b) {
    for (int j = 0; j <= N; j++) ligne[j] = j;
    for (int i = 0; i < N; i++) {
        int diag = ligne[0];
        ligne[0] = i + 1;
        for (int j = 0; j < N; j++) {
            int haut = ligne[j + 1];
            ligne[j + 1] = min(min(haut, ligne[j]) + 1, diag + (a[i] != b[j]));
            diag = haut;
        }
    }
    return ligne[N];
}
int main(void) {
    int x = 1;
    for (int i = 0; i < N; i++) {
        x = (x * 75 + 74) % 65537;
        a[i] = x % 4;
        x = (x * 75 + 74) % 65537;
        b[i] = x % 4;
    }
    printf("%d\n", distance(a, b));
}

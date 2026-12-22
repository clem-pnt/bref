#include <stdio.h>
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int s = 0;
    for (int i = 0; i < N; i++) t[i] = alea(201) - 100;
    for (int tour = 0; tour < 150; tour++) {
        int max = 0, cours = 0;
        for (int i = tour; i < N; i++) {
            cours += t[i];
            if (cours < 0) cours = 0;
            if (cours > max) max = cours;
        }
        s += max;
    }
    printf("%d\n", s);
}

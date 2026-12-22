#include <stdio.h>
#define N 100000
static int t[N];
int main(void) {
    for (int i = 0; i < N; i++) t[i] = i % 10;
    for (int tour = 0; tour < 200; tour++)
        for (int i = 1; i < N; i++) t[i] = (t[i] + t[i - 1]) % 1000;
    printf("%d\n", t[N - 1]);
}

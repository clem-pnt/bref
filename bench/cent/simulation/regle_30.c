#include <stdio.h>
#define N 4001
static int a[N], b[N];
int main(void) {
    int s = 0;
    a[2000] = 1;
    for (int tour = 0; tour < 4000; tour++) {
        s += a[2000];
        for (int i = 1; i < N - 1; i++) b[i] = a[i - 1] != (a[i] || a[i + 1]);
        for (int i = 1; i < N - 1; i++) a[i] = b[i];
    }
    printf("%d\n", s);
}

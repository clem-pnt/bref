#include <stdio.h>
#define N 36000
static int t[N];
int main(void) {
    int x = 1;
    for (int i = 0; i < N; i++) {
        x = (x * 75 + 74) % 65537;
        t[i] = x;
    }
    for (int i = 1; i < N; i++) {
        int j = i;
        x = t[i];
        while (j > 0 && t[j - 1] > x) {
            t[j] = t[j - 1];
            j--;
        }
        t[j] = x;
    }
    printf("%d\n%d\n%d\n", t[0], t[18000], t[35999]);
}

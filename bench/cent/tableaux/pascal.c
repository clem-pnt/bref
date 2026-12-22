#include <stdio.h>
#define N 5000
static int l[N];
int main(void) {
    l[0] = 1;
    for (int i = 1; i < N; i++)
        for (int j = i; j > 0; j--) l[j] = (l[j] + l[j - 1]) % 10007;
    printf("%d\n%d\n", l[2500], l[17]);
}

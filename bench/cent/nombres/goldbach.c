#include <stdio.h>
#define N 20000
static int compose[N];
int main(void) {
    int s = 0;
    for (int i = 2; i < N; i++)
        if (!compose[i])
            for (int j = i + i; j < N; j += i) compose[j] = 1;
    for (int i = 4; i < N; i += 2)
        for (int p = 2; p <= i / 2; p++)
            if (!compose[p] && !compose[i - p]) s++;
    printf("%d\n", s);
}

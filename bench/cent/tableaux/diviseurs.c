#include <stdio.h>
#define N 1000000
static int s[N];
int main(void) {
    int nb = 0;
    for (int i = 1; i < N; i++)
        for (int j = i * 2; j < N; j += i) s[j] += i;
    for (int i = 1; i < N; i++)
        if (i < s[i] && s[i] < N && s[s[i]] == i) nb++;
    printf("%d\n", nb);
}

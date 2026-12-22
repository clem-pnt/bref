#include <stdio.h>
#define MAX 5000000
static int barre[MAX];
int main(void) {
    int nb = 0;
    for (int i = 2; i < MAX; i++)
        if (!barre[i]) {
            nb++;
            for (int j = i + i; j < MAX; j += i) barre[j] = 1;
        }
    printf("%d\n", nb);
}

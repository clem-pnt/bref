#include <stdio.h>
#define CIBLE 1000000
static int f[CIBLE + 1];
int main(void) {
    int piece[] = {1, 2, 5, 10, 20, 50, 100, 200};
    f[0] = 1;
    for (int i = 0; i < 8; i++)
        for (int c = piece[i]; c <= CIBLE; c++) f[c] = (f[c] + f[c - piece[i]]) % 1000003;
    printf("%d\n", f[CIBLE]);
}

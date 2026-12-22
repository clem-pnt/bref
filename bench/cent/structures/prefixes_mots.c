#include <stdio.h>
#define MAX 400000
static int fils[MAX][4], fins[MAX], nb = 1;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int neufs = 0;
    for (int i = 0; i < 200000; i++) {
        int p = 0;
        for (int k = 0; k < 9; k++) {
            int *f = &fils[p][alea(4)];
            if (!*f) *f = nb++;
            p = *f;
        }
        if (!fins[p]++) neufs++;
    }
    printf("%d\n%d\n", neufs, nb);
}

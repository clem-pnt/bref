#include <stdio.h>
int main(void) {
    int max = 0, qui = 0;
    for (int i = 1; i < 100000; i++) {
        int n = i, l = 1;
        while (n != 1) {
            if (n % 2) n = 3 * n + 1;
            else n = n / 2;
            l++;
        }
        if (l > max) {
            max = l;
            qui = i;
        }
    }
    printf("%d\n%d\n", qui, max);
}

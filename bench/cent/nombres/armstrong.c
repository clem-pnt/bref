#include <stdio.h>
int main(void) {
    for (int n = 1; n < 1000000; n++) {
        int l = 0, s = 0;
        for (int x = n; x; x /= 10) l++;
        for (int x = n; x; x /= 10) {
            int p = 1;
            for (int k = 0; k < l; k++) p *= x % 10;
            s += p;
        }
        if (s == n) printf("%d\n", n);
    }
}

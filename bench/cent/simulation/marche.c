#include <stdio.h>
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int retours = 0, px = 0, py = 0, max = 0;
    for (int i = 0; i < 5000000; i++) {
        int d = alea(4);
        if (d == 0) px++;
        else if (d == 1) px--;
        else if (d == 2) py++;
        else py--;
        if (!px && !py) retours++;
        if (px > max) max = px;
    }
    printf("%d\n%d\n%d\n%d\n", retours, max, px, py);
}

#include <stdio.h>
static int h[256];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    int max = 0;
    for (int i = 0; i < 3000000; i++) {
        int a = alea(256);
        h[(a + alea(256)) % 256]++;
    }
    for (int i = 0; i < 256; i++)
        if (h[max] < h[i]) max = i;
    printf("%d\n%d\n", max, h[max]);
}

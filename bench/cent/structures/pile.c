#include <stdio.h>
#define MAX 1000
static int p[MAX], h;
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
void empiler(int x) { p[h++] = x; }
int depiler(void) { return p[--h]; }
int main(void) {
    int s = 0;
    for (int i = 0; i < 3000000; i++)
        if (!h || (h < MAX && alea(2) < 1)) empiler(i);
        else s = (s + depiler()) % 1000003;
    printf("%d\n%d\n", s, h);
}

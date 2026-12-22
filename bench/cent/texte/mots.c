#include <stdio.h>
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) {
        int c = alea(27);
        t[i] = c < 26 ? 'A' + c : ' ';
    }
    int mots = 0, max = 0;
    for (int tour = 0; tour < 100; tour++) {
        int l = 0;
        for (int i = tour; i < N; i++)
            if (t[i] == ' ') l = 0;
            else {
                if (!l) mots++;
                if (++l > max) max = l;
            }
    }
    printf("%d\n%d\n", mots, max);
}

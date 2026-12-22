#include <stdio.h>
static int na[26], nb[26];
#define N 200000
static int t[N];
static int graine = 1;
int alea(int n) {
    graine = (graine * 1103 + 12345) % 1000003;
    return graine % n;
}
int main(void) {
    for (int i = 0; i < N; i++) t[i] = 'A' + alea(4);
    int trouves = 0;
    for (int tour = 0; tour < 5; tour++) {
        int l = 5 + tour;
        for (int i = l; i < N - l; i++) {
            int k = 0;
            for (int j = 0; j < 26; j++) na[j] = nb[j] = 0;
            for (int j = 0; j < l; j++) {
                na[t[j] % 26]++;
                nb[t[i + j] % 26]++;
            }
            while (k < 26 && na[k] == nb[k]) k++;
            trouves += k == 26;
        }
    }
    printf("%d\n", trouves);
}

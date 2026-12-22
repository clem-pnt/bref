#include <stdio.h>
int pgcd(int a, int b) {
    while (b) {
        int r = a % b;
        a = b;
        b = r;
    }
    return a;
}
int main(void) {
    int s = 0;
    for (int i = 1; i < 1500; i++)
        for (int j = 1; j < 1000; j++) s += pgcd(i, j);
    printf("%d\n", s);
}

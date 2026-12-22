#include <stdio.h>
int envers(int n) {
    int r = 0;
    for (; n; n /= 10) r = r * 10 + n % 10;
    return r;
}
int main(void) {
    int nb = 0;
    for (int i = 0; i < 2000000; i++) nb += i == envers(i);
    printf("%d\n", nb);
}

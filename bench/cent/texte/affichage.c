#include <stdio.h>
int main(void) {
    for (int i = 0; i < 300000; i++) {
        printf("%d\n", i * 7);
        putchar('A' + i % 26);
        putchar(' ');
        putchar('a' + i % 26);
        putchar('\n');
    }
}

#include <stdio.h>
int main(void) {
    int total = 0;
    for (int tour = 0; tour < 10; tour++)
        for (int i = 1; i < 100000; i++) {
            int n = i + tour;
            while (n != 1) {
                if (n % 2) n = 3 * n + 1;
                else n = n / 2;
                total++;
            }
        }
    printf("%d\n", total);
}

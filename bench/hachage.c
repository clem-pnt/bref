#include <stdio.h>
#define CASES 2097152
static int table[CASES];
int main(void) {
    int x = 1, essais = 0, nb = 0;
    for (int i = 0; i < 3000000; i++) {
        x = (x * 1103 + 12345) % 1000003;
        int h = x * 31 % CASES;
        while (table[h] && table[h] != x + 1) {
            h = (h + 1) % CASES;
            essais++;
        }
        if (!table[h]) {
            table[h] = x + 1;
            nb++;
        }
    }
    printf("%d\n%d\n", nb, essais);
}

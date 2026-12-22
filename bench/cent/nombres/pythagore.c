#include <stdio.h>
#define N 1500
int main(void) {
    int nb = 0;
    for (int a = 1; a < N; a++)
        for (int b = a; b < N; b++) {
            int c = b;
            while (c * c < a * a + b * b) c++;
            if (c < N && c * c == a * a + b * b) nb++;
        }
    printf("%d\n", nb);
}

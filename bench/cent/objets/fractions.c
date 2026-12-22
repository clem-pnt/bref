#include <stdio.h>
struct fraction { int num, den; };
int pgcd(int a, int b) { return b ? pgcd(b, a % b) : a; }
struct fraction ajouter(struct fraction a, int n, int d) {
    struct fraction r = {a.num * d + n * a.den, a.den * d};
    int p = pgcd(r.num, r.den);
    r.num /= p;
    r.den /= p;
    return r;
}
int main(void) {
    int s = 0;
    for (int tour = 1; tour < 60000; tour++) {
        struct fraction f = {0, 1};
        for (int k = 1; k < 9; k++) f = ajouter(f, 1 + tour % (k + 3), k);
        s = (s + f.num + f.den) % 1000003;
    }
    printf("%d\n", s);
}

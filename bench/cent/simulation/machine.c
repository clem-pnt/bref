#include <stdio.h>
enum { CHARGER, AJOUTER, SOUSTRAIRE, SAUTER, COPIER, ARRET, RESTE };
struct instr { int op, a, b; };
static const struct instr prog[] = {
    {CHARGER, 0, 1500000}, {CHARGER, 1, 0}, {CHARGER, 2, 1}, {CHARGER, 5, 1}, {COPIER, 3, 2}, {AJOUTER, 2, 1},
    {COPIER, 1, 3}, {RESTE, 2, 10007}, {SOUSTRAIRE, 0, 5}, {SAUTER, 0, 4}, {ARRET, 0, 0}};
static int r[8];
int main(void) {
    for (const struct instr *p = prog;;) {
        struct instr i = *p++;
        switch (i.op) {
            case CHARGER: r[i.a] = i.b; break;
            case AJOUTER: r[i.a] += r[i.b]; break;
            case SOUSTRAIRE: r[i.a] -= r[i.b]; break;
            case SAUTER: if (r[i.a]) p = prog + i.b; break;
            case COPIER: r[i.a] = r[i.b]; break;
            case RESTE: r[i.a] %= i.b; break;
            default: printf("%d\n%d\n", r[1], r[2]); return 0;
        }
    }
}

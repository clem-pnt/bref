"""Générateur C99, à partir de l'arbre produit par bref.Parseur."""

BIN = {'a': '+', 's': '-', 'm': '*', 'd': '/', 'h': '%', 'l': '<',
       'q': '==', 'x': '!=', 'b': '&&', 'o': '||'}
UN = {'n': '!', 'u': '-'}
CFLAGS = ['-std=c99', '-O2', '-fwrapv']     # -fwrapv : débordement défini (modulo 2^32)
C_LIRE = r"""static int lire(void) {
    char s[32], *fin;
    long n;
    if (scanf("%31s", s) != 1) {
        fprintf(stderr, "lecture : fin de l'entree\n");
        exit(1);
    }
    errno = 0;
    n = strtol(s, &fin, 10);
    if (*fin || errno || n < INT_MIN || n > INT_MAX) {
        fprintf(stderr, "lecture : entier 32 bits attendu, '%s' recu\n", s);
        exit(1);
    }
    return (int)n;
}
"""
C_HASARD = r"""static uint32_t etat;
static int seme;
static inline void semer(int graine) {
    etat = (uint32_t)graine;
    seme = 1;
}
static int hasard(int n) {              /* splitmix32 ; rend 0 a n-1, ou 0 si n < 1 */
    uint32_t x;
    if (!seme) {
        FILE *f = fopen("/dev/urandom", "rb");
        if (!f || fread(&etat, sizeof etat, 1, f) != 1) etat = (uint32_t)time(NULL) * 2654435761u;
        if (f) fclose(f);
        seme = 1;
    }
    x = etat += 0x9E3779B9u;
    x = (x ^ (x >> 16)) * 0x21F0AAADu;
    x = (x ^ (x >> 15)) * 0x735A2D97u;
    x ^= x >> 15;
    return n < 1 ? 0 : (int)((uint64_t)x * (uint32_t)n >> 32);
}
"""
C_INDICE = r"""#ifdef SANS_VERIF
#define INDICE(i, taille, nom, ligne) (i)
#else
#define INDICE(i, taille, nom, ligne) indice(i, taille, nom, ligne)
static inline int indice(int i, int taille, const char *nom, int ligne) {
    if ((unsigned)i >= (unsigned)taille) {
        fprintf(stderr, "ligne %d : indice %d hors limites pour %s (taille %d)\n",
                ligne, i, nom, taille);
        exit(1);
    }
    return i;
}
#endif
"""


def chaine(octets):
    """Contenu d'une chaîne C ou GNU as : tout ce qui n'est pas anodin passe en octal."""
    return ''.join(chr(o) if chr(o).isascii() and (chr(o).isalnum() or chr(o) in " .,;:!'()+-*/=<>_")
                   else f"\\{o:03o}" for o in octets)


def variable(nom):
    """@aT et @nT : adresse et taille du tableau reçu en paramètre T."""
    return {'@a': 'z_', '@n': 'n_'}.get(nom[:2], 'v_') + nom.lstrip('@')[nom[0] == '@':]


class GenC:
    def __init__(self, prog):
        self.prog, self.temps = prog, 0
        self.fonction, self.reprise = None, False       # (nom, paramètres), un appel terminal à elle-même ?

    def temp(self):
        self.temps += 1
        return f"t_{self.temps}"

    # Une expression rend (code C, contient un appel ou un arrêt possible ?, sensible à l'ordre ?)
    def expr(self, e):
        g = e[0]
        if g == 'nombre':
            n = e[1]                                    # -2147483648 ne s'écrit pas en C
            return str(n) if n >= 0 else f"({n})" if n > -2**31 else '(-2147483647 - 1)', False, False
        if g == 'nom':
            return variable(e[1]), False, False
        if g == 'adr':
            return 'z_' + e[1], False, False
        if g == 'jet':
            return f"hasard({self.expr(e[1])[0]})", True, True
        if g == 'g':
            return 'g_' + e[1], False, True
        if g == 'k':
            return 'lire()', True, True
        if g == 'gk':
            return 'getchar()', True, True
        if g in ('z', 'zp'):
            indice, appel, _ = self.indice(*e[1:4], g == 'zp')
            return f"z_{e[1]}[{indice}]", appel, True
        if g == 'un':
            c, appel, sens = self.expr(e[2])
            return f"({UN[e[1]]}{c})", appel, sens
        args = [self.expr(x) for x in (e[2:] if g == 'bin' else e[2])]
        appel = any(a[1] for a in args)
        codes, avant = [a[0] for a in args], []
        # C ne fixe pas l'ordre d'évaluation : on l'impose par des temporaires.
        # (&& et || sont déjà ordonnés en C.)
        sensibles = [k for k, a in enumerate(args) if a[2]]
        if appel and len(sensibles) > 1 and e[1:2] not in (('b',), ('o',)):
            for k in sensibles[:-1]:
                t = self.temp()
                avant.append(f"{t} = {codes[k]}")
                codes[k] = t
        code = (f"({codes[0]} {BIN[e[1]]} {codes[1]})" if g == 'bin'
                else f"f_{e[1]}({', '.join(codes)})")
        if avant:
            code = f"({', '.join(avant)}, {code})"
        return code, appel or g == 'c', bool(sensibles) or g == 'c'

    def indice(self, nom, e, ligne, recu):
        c, appel, sens = self.expr(e)
        sur = not recu and e[0] == 'nombre' and 0 <= e[1] < self.prog.tableaux[nom]
        appel = appel or not sur                        # un mauvais indice arrête le programme
        return f'INDICE({c}, {"n_" + nom if recu else self.prog.tableaux[nom]}, "{nom}", {ligne})', appel, sens

    def bloc(self, instrs, tab):
        out = []
        for ins in instrs:
            g = ins[0]
            if g in ('v', 'vg'):
                out.append(f"{tab}{g[-1]}_{ins[1]} = {self.expr(ins[2])[0]};")
            elif g in ('vz', 'vzp'):
                indice, appel, _ = self.indice(*ins[1:4], g == 'vzp')
                code, appel2, sens2 = self.expr(ins[-1])
                if appel and sens2 or appel2 and ins[2][0] != 'nombre':         # l'indice passe avant la valeur
                    t = self.temp()
                    out.append(f"{tab}{t} = {indice};")
                    indice = t
                out.append(f"{tab}z_{ins[1]}[{indice}] = {code};")
            elif g == 'r' and ins[1][0] == 'c' and self.fonction and ins[1][1] == self.fonction[0]:
                self.reprise = True                     # appel terminal à elle-même : une boucle, sans pile
                changes = [(p, self.expr(a)[0]) for p, a in zip(self.fonction[1], ins[1][2]) if a != ('nom', p)]
                out.append(tab + '{')
                out += [f"{tab}    int {'*' * (p[:2] == '@a')}s_{k} = {a};" for k, (p, a) in enumerate(changes)]
                out += [f"{tab}    {variable(p)} = s_{k};" for k, (p, _) in enumerate(changes)]
                out += [f"{tab}    goto debut;", tab + '}']
            elif g == 'r':
                out.append(f"{tab}return {self.expr(ins[1])[0]};")
            elif g == 'q':
                out.append(f"{tab}exit({self.expr(ins[1])[0]});")
            elif g == 'p':
                out.append(f'{tab}printf("%d\\n", {self.expr(ins[1])[0]});')
            elif g == 'pt':
                out.append(f"{tab}putchar({self.expr(ins[1])[0]});")
            elif g == 'texte':
                for k in range(0, len(ins[1]), 4000):   # C99 garantit 4095 caractères par chaîne
                    part = ins[1][k:k + 4000]
                    out.append(f'{tab}fwrite("{chaine(part)}", 1, {len(part)}, stdout);')
            elif g == 'semer':
                out.append(f"{tab}semer({self.expr(ins[1])[0]});")
            elif g == 'j':
                out.append(tab + 'break;')
            elif g == 'c':
                out.append(f"{tab}{self.expr(ins)[0]};")
            else:
                cond = self.expr(ins[1])[0]
                cond = cond if cond[0] == '(' else f"({cond})"
                out += [f"{tab}{'if' if g == 'i' else 'while'} {cond} {{", *self.bloc(ins[2], tab + '    ')]
                while g == 'i' and ins[3] and len(ins[3]) == 1 and ins[3][0][0] == 'i':     # else if
                    ins = ins[3][0]
                    cond = self.expr(ins[1])[0]
                    cond = cond if cond[0] == '(' else f"({cond})"
                    out += [f"{tab}}} else if {cond} {{", *self.bloc(ins[2], tab + '    ')]
                if g == 'i' and ins[3] is not None:
                    out += [f"{tab}}} else {{", *self.bloc(ins[3], tab + '    ')]
                out.append(tab + '}')
        return out

    def temporaires(self):
        return [f"    int t_{k};" for k in range(1, self.temps + 1)]


def generer(prog):
    gen, protos, corps = GenC(prog), [], []
    for nom, params, locales, instrs in prog.fonctions:
        gen.temps, gen.fonction, gen.reprise = 0, (nom, params), False
        lignes = gen.bloc(instrs, '    ')
        sig = f"int f_{nom}({', '.join(('int *' if p[:2] == '@a' else 'int ') + variable(p) for p in params) or 'void'})"
        protos.append(sig + ';')
        corps += ['', sig + ' {', *['debut:;'] * gen.reprise, *(f"    int v_{v} = 0;" for v in locales),
                  *gen.temporaires(), *lignes, '    return 0;', '}']
    gen.temps, gen.fonction = 0, None
    init = [f"    g_{nom} = {gen.expr(e)[0]};" for nom, e in prog.init]
    return '\n'.join([f"/* Généré par bref.py. Compiler avec {' '.join(CFLAGS)} */",
                      *(f'#include <{h}.h>' for h in ('errno', 'limits', 'stdint', 'stdio', 'stdlib', 'time')), '',
                      *[C_LIRE] * prog.lit, *[C_HASARD] * prog.hasard, *[C_INDICE] * bool(prog.tableaux),
                      *(f"static int g_{g};" for g in prog.globales),
                      *(f"static int z_{z}[{n}];" for z, n in prog.tableaux.items()),
                      *protos, *corps, '', 'int main(void) {', *gen.temporaires(), *init,
                      '    return f_MAIN();', '}', ''])

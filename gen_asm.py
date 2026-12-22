"""Générateur assembleur x86-64 Linux (GNU as, syntaxe Intel), sans libc, avec optimisations.

- eax, ecx, edx : brouillon. VOL : volatils, écrasés par tout appel. SAUV : préservés par l'appelé.
- Appels : jusqu'à 6 arguments dans VOL ; au-delà, tous sur la pile (de gauche à droite,
  dépilés par l'appelant). Résultat dans eax.
- Une fonction sans appel garde ses locales dans VOL ; les autres dans SAUV, puis sur la pile.
- Les premiers `i ... r ... e` d'une fonction s'exécutent avant toute sauvegarde de registre.
- `r c...` devient un saut (récursion terminale). Diviser par une constante devient une multiplication,
  ou un décalage. optim.py passe avant : voir là-bas pour les indices et les boucles.
"""
from gen_c import chaine
from optim import Appels, accumuler, etaler, lit, optimiser, pas_constant

VOL = ['edi', 'esi', 'r8d', 'r9d', 'r10d', 'r11d']
SAUV = ['ebx', 'ebp', 'r12d', 'r13d', 'r14d', 'r15d']
R64 = {r: r[:-1] if r[0] == 'r' else 'r' + r[1:] for r in VOL + SAUV + ['eax', 'ecx', 'edx']}
OPS = {'a': 'add', 's': 'sub', 'm': 'imul'}
COND = {'l': ('l', 'ge'), 'q': ('e', 'ne'), 'x': ('ne', 'e')}           # si vrai, si faux
INVERSE = {'l': ('g', 'le'), 'q': ('e', 'ne'), 'x': ('ne', 'e')}        # opérandes échangés


# ---------------------------------------------------------- analyses de l'arbre
def int32(n):
    return (n + 2**31) % 2**32 - 2**31


def calculer(op, a, b):
    """Valeur constante de `op a b`, ou None (division indéfinie)."""
    if op in 'dh':
        if b == 0 or (a, b) == (-2**31, -1):
            return None
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        return q if op == 'd' else a - b * q
    return int32({'a': a + b, 's': a - b, 'm': a * b, 'l': a < b, 'q': a == b, 'x': a != b,
                  'b': bool(a and b), 'o': bool(a or b)}[op])


def plier(e):
    """Calcule d'avance les sous-expressions constantes et retire les opérations neutres."""
    if isinstance(e, list):
        return [plier(x) for x in e]
    if not isinstance(e, tuple):
        return e
    e = tuple(plier(x) for x in e)
    if e[0] == 'un' and e[2][0] == 'nombre':
        return 'nombre', int32(-e[2][1]) if e[1] == 'u' else int(not e[2][1])
    if e[0] == 'bin':
        _, op, a, b = e
        if a[0] == b[0] == 'nombre':
            v = calculer(op, a[1], b[1])
            return e if v is None else ('nombre', v)
        if op in 'as' and b[0] == 'nombre' and a[0] == 'bin' and a[1] in 'as' and a[3][0] == 'nombre':
            n = int32((b[1] if op == 'a' else -b[1]) + (a[3][1] if a[1] == 'a' else -a[3][1]))
            a, op, b = a[2], 'a' if n >= 0 else 's', ('nombre', int32(abs(n)))
            e = 'bin', op, a, b                         # (x + 1) + 2 = x + 3
        if b == ('nombre', 0) and op in 'as' or b == ('nombre', 1) and op in 'md':
            return a
        if a == ('nombre', 0) and op == 'a' or a == ('nombre', 1) and op == 'm':
            return b
    return e


def appelle(e):
    """Contient un appel (fonction ou support d'exécution) : écrase VOL, peut modifier une globale."""
    if isinstance(e, tuple) and e[0] in ('c', 'k', 'gk', 'jet', 'semer', 'p', 'pt', 'texte'):
        return True
    return isinstance(e, (tuple, list)) and any(appelle(x) for x in e)


def lie(e):
    """Contient un 'soit' ?"""
    return isinstance(e, (tuple, list)) and (e[:1] == ('soit',) or any(lie(x) for x in e))


def affectees(instrs):
    """Locales affectées, dans l'ordre du texte, avec : est-ce au premier niveau du corps ?"""
    for ins in instrs:
        if ins[0] == 'v':
            yield ins[1], True
        elif ins[0] == 'tour':
            yield from affectees(ins[1])
        elif ins[0] in ('i', 'w'):
            for bloc in ins[2:]:
                yield from ((v, False) for v, _ in affectees(bloc or []))


def usages(noeud, poids, compte):
    """Compte les usages de chaque locale ; une boucle multiplie le poids par 8."""
    if isinstance(noeud, list):
        for x in noeud:
            usages(x, poids, compte)
    elif isinstance(noeud, tuple):
        if noeud[0] in ('nom', 'v', 'soit'):
            compte[noeud[1]] = compte.get(noeud[1], 0) + poids
        for x in noeud[1:]:
            usages(x, poids * 8 if noeud[0] == 'w' else poids, compte)


def a_zero(corps, locales):
    """Locales qui doivent partir de 0, faute d'affectation certaine."""
    r, vues = [], set()
    for v, direct in affectees(corps):
        if v in locales and v not in vues and not direct:
            r.append(v)
        vues.add(v)
    return r


# ------------------------------------------------------------------ générateur
class GenAsm:
    def __init__(self, prog, verif):
        self.prog, self.verif = prog, verif
        self.out, self.froid, self.nb = [], [], 0
        self.textes = {}                        # octets -> étiquette
        self.noms = dict.fromkeys(prog.tableaux)    # tableaux cités dans les messages d'erreur
        self.places = {}                        # locale -> registre, ou décalage sur la pile
        self.libres = list(VOL)                 # volatils disponibles pour les calculs
        self.prof = 0                           # mots empilés en cours de calcul
        self.epilogue = []

    def em(self, *lignes):
        self.out += ['    ' + x for x in lignes]

    def etiq(self, nom=None):
        if nom is None:
            self.nb += 1
            return f".L{self.nb}"
        self.out.append(nom + ':')

    def empiler(self, reg):
        self.em(f"push {R64[reg]}")
        self.prof += 1

    def depiler(self, reg):
        self.em(f"pop {R64[reg]}")
        self.prof -= 1

    def copier(self, dest, src):
        if dest != src:
            self.em(f"xor {dest}, {dest}" if src == '0' and dest in R64 else f"mov {dest}, {src}")

    # ---- opérandes
    def simple(self, e):
        """Opérande direct (immédiat, registre ou mémoire), ou None s'il faut du calcul."""
        if e[0] == 'nombre':
            return str(e[1])
        if e[0] == 'nom':
            place = self.places[e[1]]
            return place if isinstance(place, str) else f"dword ptr [rsp + {place + 8 * self.prof}]"
        if e[0] == 'g':
            return f"dword ptr [g_{e[1]}]"
        if e[0] == 'adr':
            return f"offset z_{e[1]}"
        return None

    def reportable(self, a, b):
        """a peut-il être lu après l'évaluation de b sans changer de valeur ?"""
        return self.simple(a) is not None and not (a[0] == 'g' and appelle(b))

    def deux(self, a, b, memoire=False):
        """Évalue a puis b. Rend (registre modifiable de a, opérande de b). Avec `memoire`, b peut
        rester une case dont l'indice est dans eax : à utiliser tout de suite."""
        if self.simple(b) is not None:
            self.expr(a)
            return 'eax', self.simple(b)
        if self.reportable(a, b):
            self.expr(b, 'ecx')
            self.expr(a)
            return 'eax', 'ecx'
        if self.libres and not appelle(b):
            t = self.libres.pop()
            self.expr(a, t)
            y = self.case(*b[1:])[0] if memoire and b[0] == 'z' else self.expr(b, 'ecx') or 'ecx'
            self.libres.append(t)
            return t, y
        self.expr(a)
        self.empiler('eax')
        self.expr(b, 'ecx')
        self.depiler('eax')
        return 'eax', 'ecx'

    def cmp(self, reg, y):
        self.em(f"test {reg}, {reg}" if y == '0' else f"cmp {reg}, {y}")

    def comparer(self, op, a, b):
        """Émet la comparaison ; rend les conditions (si vrai, si faux)."""
        ga, gb = self.simple(a), self.simple(b)
        if ga in R64 and gb is not None:
            self.cmp(ga, gb)
        elif gb in R64 and ga is not None:
            self.cmp(gb, ga)
            return INVERSE[op]
        elif gb is None and self.reportable(a, b):
            self.expr(b)
            self.em(f"cmp eax, {self.simple(a)}")
            return INVERSE[op]
        else:
            self.cmp(*self.deux(a, b, True))
        return COND[op]

    def case(self, nom, e, ligne, dst='eax'):
        """Évalue et vérifie l'indice (sauf si ligne est None). Rend (adresse, dépend-elle de dst ?)."""
        taille = self.prog.tableaux[nom]
        if e[0] == 'dec':                               # locale + constante
            reg = self.simple(e[1])
            if reg not in R64:
                self.expr(e[1], dst)
                reg = dst
            return f"dword ptr [z_{nom} + {R64[reg]}*4 {'-' if e[2] < 0 else '+'} {4 * abs(e[2])}]", reg == dst
        if e[0] == 'nombre' and 0 <= e[1] < taille:
            return f"dword ptr [z_{nom} + {4 * e[1]}]", False
        reg = self.simple(e)
        if reg not in R64:
            self.expr(e, dst)
            reg = dst
        if self.verif and ligne is not None:
            err = self.etiq()
            self.em(f"cmp {reg}, {taille}", f"jae {err}")
            self.froid += [err + ':', f"    mov edi, {reg}", f"    mov esi, {taille}",
                           f"    mov edx, offset n_{nom}", f"    mov ecx, {ligne}", '    jmp rt_indice']
        return f"dword ptr [z_{nom} + {R64[reg]}*4]", reg == dst

    def case_recue(self, nom, e, ligne, taille, dst='eax'):
        """Comme case, pour un tableau reçu en paramètre. Rend le registre de l'indice."""
        reg = self.simple(e)
        if reg not in R64:
            self.expr(e, dst)
            reg = dst
        if self.verif:
            err, taille = self.etiq(), self.simple(taille)
            self.noms[nom] = None
            self.em(f"cmp {reg}, {taille}", f"jae {err}")
            self.froid += [err + ':', f"    mov edx, {taille}", f"    mov edi, {reg}", '    mov esi, edx',
                           f"    mov edx, offset n_{nom}", f"    mov ecx, {ligne}", '    jmp rt_indice']
        return reg

    def adresse(self, zone, reg):
        """Adresse de la case reg d'un tableau reçu ; peut utiliser ecx."""
        base = self.simple(zone)
        if base not in R64:
            self.em(f"mov ecx, {base}")
            base = 'ecx'
        return f"dword ptr [{R64[base]} + {R64[reg]}*4]"

    def ranger_recue(self, nom, e, ligne, zone, taille, valeur):
        if valeur[0] == 'nombre' or self.simple(valeur) in R64:
            reg = self.case_recue(nom, e, ligne, taille)
            self.em(f"mov {self.adresse(zone, reg)}, {self.simple(valeur)}")
        elif self.simple(e) in R64 or self.libres and not appelle(valeur):
            t = self.libres.pop() if self.simple(e) not in R64 else None
            reg = self.case_recue(nom, e, ligne, taille, t)
            self.expr(valeur)
            self.em(f"mov {self.adresse(zone, reg)}, eax")
            self.libres += [t] * (t is not None)
        else:
            self.case_recue(nom, e, ligne, taille)
            self.empiler('eax')
            self.expr(valeur)
            self.depiler('edx')
            self.em(f"mov {self.adresse(zone, 'edx')}, eax")

    # ---- expressions
    def expr(self, e, dst='eax'):
        """Résultat dans dst. Si dst abrite une locale lue par e, elle n'est écrasée qu'après."""
        g, direct = e[0], self.simple(e)
        if direct is not None:
            self.copier(dst, direct)
        elif g in ('k', 'gk'):
            self.em('call rt_lire' if g == 'k' else 'call rt_car')
            self.copier(dst, 'eax')
        elif g == 'z':
            self.copier(dst, self.case(*e[1:])[0])
        elif g == 'zp':
            reg = self.case_recue(*e[1:4], e[5])
            self.copier(dst, self.adresse(e[4], reg))
        elif g == 'soit':
            self.ranger(self.simple(('nom', e[1])), e[2])
            self.expr(e[3], dst)
        elif g == 'si':
            sinon, fin = self.etiq(), self.etiq()
            self.sauter(e[1], sinon, False)
            self.expr(e[2], dst)
            self.em(f"jmp {fin}")
            self.etiq(sinon)
            self.expr(e[3], dst)
            self.etiq(fin)
        elif g == 'jet':
            self.expr(e[1])
            self.em('call rt_hasard')
            self.copier(dst, 'eax')
        elif g == 'c':
            self.arguments(e[2])
            self.em(f"call f_{e[1]}")
            if len(e[2]) > len(VOL):
                self.em(f"add rsp, {8 * len(e[2])}")
                self.prof -= len(e[2])
            self.copier(dst, 'eax')
        elif e[1] == 'u':
            self.expr(e[2], dst)
            self.em(f"neg {dst}")
        elif e[1] == 'n':
            reg = self.simple(e[2])
            if reg not in R64:
                self.expr(e[2])
                reg = 'eax'
            self.em(f"test {reg}, {reg}", 'sete al', f"movzx {dst}, al")
        elif e[1] in COND:
            vrai, _ = self.comparer(*e[1:])
            self.em(f"set{vrai} al", f"movzx {dst}, al")
        elif e[1] in 'bo':
            faux, fin = self.etiq(), self.etiq()
            self.sauter(e, faux, False)
            self.em(f"mov {dst}, 1", f"jmp {fin}")
            self.etiq(faux)
            self.em(f"xor {dst}, {dst}")
            self.etiq(fin)
        elif e[1] in OPS:
            self.arith(*e[1:], dst)
        else:
            self.diviser(*e[1:], dst)

    def arith(self, op, a, b, dst):
        ga, gb = self.simple(a), self.simple(b)
        if op == 'm' and a[0] == 'nombre' and b[0] != 'nombre':
            a, b, ga, gb = b, a, gb, ga
        if op == 'a' and gb == dst and ga is None:      # V = ... + V : comme V + ..., rien n'est lu après
            a, b, ga, gb = b, a, gb, ga
        if op == 'm' and b[0] == 'nombre':
            n = b[1]
            if n > 1 and n & (n - 1) == 0:
                self.expr(a, dst)
                self.em(f"shl {dst}, {n.bit_length() - 1}")
                return
            if ga not in R64:
                self.expr(a, dst)
                ga = dst
            self.em(f"lea {dst}, [{R64[ga]} + {R64[ga]}*{n - 1}]" if n in (3, 5, 9) else f"imul {dst}, {ga}, {gb}")
        elif ga == dst and gb is None:                  # V = V op ..., sur place
            if b[0] == 'z':
                gb = self.case(*b[1:])[0]
            else:
                self.expr(b)
            self.em(f"{OPS[op]} {dst}, {gb or 'eax'}")
        elif gb is not None and gb != dst:
            if op in 'as' and ga in R64 and ga != dst and b[0] == 'nombre' and abs(b[1]) < 2**31:
                self.em(f"lea {dst}, [{R64[ga]} + {b[1] if op == 'a' else -b[1]}]")
            elif op == 'a' and ga in R64 and gb in R64 and ga != dst:
                self.em(f"lea {dst}, [{R64[ga]} + {R64[gb]}]")
            else:
                self.expr(a, dst)
                self.em(f"{OPS[op]} {dst}, {gb}")
        elif op in 'am' and ga != dst and self.reportable(a, b):
            self.expr(b, dst)                           # opération commutative
            self.em(f"{OPS[op]} {dst}, {ga}")
        elif b[0] == 'z' and dst != 'eax' and ga is not None and not appelle(b) and R64[dst] not in (case := self.case(*b[1:])[0]):
            self.copier(dst, ga)                        # V op case, directement dans dst
            self.em(f"{OPS[op]} {dst}, {case}")
        elif dst not in ('eax', 'ecx', 'edx') and ga is None and not appelle(b) and dst not in self.lus(b):
            self.expr(a, dst)                           # a attend directement dans dst
            libres = self.libres
            self.libres = [r for r in libres if r != dst]
            y = self.case(*b[1:])[0] if b[0] == 'z' else self.expr(b, 'ecx') or 'ecx'
            self.libres = libres
            self.em(f"{OPS[op]} {dst}, {y}")
        else:
            x, y = self.deux(a, b, True)
            self.em(f"{OPS[op]} {x}, {y}")
            self.copier(dst, x)

    def lus(self, e):
        """Registres des locales lues ou écrites par e."""
        r = {}
        usages(e, 1, r)
        return {self.places[v] for v in r}

    def diviser(self, op, a, b, dst):
        """'d' et 'h', ou 'D' et 'H' quand a est prouvé positif."""
        positif, reste = op in 'DH', op in 'hH'
        d = b[1] if b[0] == 'nombre' else 0
        m = abs(d)
        k = m.bit_length() - 1
        if 1 < m < 2**31:
            if positif and m == 1 << k and (reste or d > 0):
                self.expr(a, dst)
                self.em(f"and {dst}, {m - 1}" if reste else f"shr {dst}, {k}")
                return
            r = self.simple(a)
            if r not in R64:
                self.expr(a)
                r = 'eax'
            if m == 1 << k:                             # arrondi vers 0 : +(m-1) si a < 0
                self.em(f"mov ecx, {r}", *['sar ecx, 31'] * (k > 1), f"shr ecx, {32 - k}")
                if reste:
                    self.em(*[f"mov eax, {r}"] * (r != 'eax'), 'add eax, ecx', f"and eax, {m - 1}", 'sub eax, ecx')
                    self.copier(dst, 'eax')
                    return
                self.em(f"add ecx, {r}", f"sar ecx, {k}")
            else:
                # q = a * M / 2^k, avec M arrondi au-dessus (Granlund-Montgomery) ; +1 si a < 0
                s = (m - 1).bit_length() - 1
                self.em(f"mov ecx, {r}" if positif else f"movsxd rcx, {r}", f"mov edx, {2**(32 + s) // m + 1}",
                        'imul rcx, rdx', f"{'shr' if positif else 'sar'} rcx, {32 + s}")
                if not positif:
                    self.em(f"mov edx, {r}", 'sar edx, 31', 'sub ecx, edx')
                if reste:
                    self.em(f"imul ecx, ecx, {m}")
                    if dst != 'ecx':
                        self.copier(dst, r)
                        self.em(f"sub {dst}, ecx")
                    else:
                        self.copier('eax', r)
                        self.em('sub eax, ecx', 'mov ecx, eax')
                    return
            self.em(*['neg ecx'] * (d < 0))
            self.copier(dst, 'ecx')
            return
        x, y = self.deux(a, b)
        self.copier('eax', x)
        if b[0] == 'nombre':
            self.em(f"mov ecx, {y}")
            y = 'ecx'
        self.em('cdq', f"idiv {y}")
        self.copier(dst, 'edx' if reste else 'eax')

    def arguments(self, args):
        """Place les arguments là où l'appelé les attend."""
        if len(args) > len(VOL):
            for a in args:
                self.expr(a)
                self.empiler('eax')
            return
        # Ce qui précède un argument contenant un appel attend sur la pile.
        libres = self.libres
        n = max([k for k, a in enumerate(args) if appelle(a)], default=0)
        for a in args[:n]:
            self.expr(a)
            self.empiler('eax')
        for k in range(n, len(args)):
            self.expr(args[k], VOL[k])
            self.libres = [r for r in self.libres if r != VOL[k]]
        for k in reversed(range(n)):
            self.depiler(VOL[k])
        self.libres = libres

    def sauter(self, e, cible, si):
        """Saute à `cible` si la valeur de vérité de e est `si`, sinon continue."""
        op = e[1] if e[0] in ('un', 'bin') else ''
        if op in ('q', 'x') and e[3] == ('nombre', 0) and e[2][0] == 'bin' and e[2][1] in 'hH':
            e, si = e[2], si == (op == 'x')
            op = e[1]
        if e[0] == 'nombre':
            if bool(e[1]) == si:
                self.em(f"jmp {cible}")
        elif op == 'n':
            self.sauter(e[2], cible, not si)
        elif op and op in 'bo':
            if (op == 'o') == si:
                self.sauter(e[2], cible, si)
                self.sauter(e[3], cible, si)
            else:
                suite = self.etiq()
                self.sauter(e[2], suite, not si)
                self.sauter(e[3], cible, si)
                self.etiq(suite)
        elif op in ('h', 'H') and e[3][0] == 'nombre' and 1 < abs(e[3][1]) < 2**31 and abs(e[3][1]) & (abs(e[3][1]) - 1) == 0:
            reg = self.simple(e[2])
            if reg not in R64:
                self.expr(e[2])
                reg = 'eax'
            self.em(f"test {reg}, {abs(e[3][1]) - 1}", f"{'jnz' if si else 'jz'} {cible}")
        elif op in COND:
            self.em(f"j{self.comparer(op, e[2], e[3])[0 if si else 1]} {cible}")
        else:
            reg = self.simple(e)
            if reg not in R64:
                self.expr(e)
                reg = 'eax'
            self.em(f"test {reg}, {reg}", f"{'jnz' if si else 'jz'} {cible}")

    # ---- instructions
    def ranger(self, dest, e):
        op = self.simple(e)
        if dest in R64:
            self.expr(e, dest)
        elif op in R64 or e[0] == 'nombre':
            self.em(f"mov {dest}, {op}")
        else:
            self.expr(e)
            self.em(f"mov {dest}, eax")

    def ranger_case(self, nom, e, ligne, valeur):
        t = self.libres.pop() if self.libres and not appelle(valeur) else None
        adresse, volatil = self.case(nom, e, ligne, t or 'eax')
        if t or not volatil or valeur[0] == 'nombre' or self.simple(valeur) in R64:
            self.ranger(adresse, valeur)
        else:
            self.empiler('eax')
            self.expr(valeur)
            self.depiler('ecx')
            self.em(f"mov {adresse.replace('rax', 'rcx')}, eax")
        if t:
            self.libres.append(t)

    def bloc(self, instrs, sortie=None):
        for ins in instrs:
            g = ins[0]
            if g == 'v':
                self.ranger(self.simple(('nom', ins[1])), ins[2])
            elif g == 'vg':
                self.ranger(f"dword ptr [g_{ins[1]}]", ins[2])
            elif g == 'vz':
                self.ranger_case(*ins[1:])
            elif g == 'vzp':
                self.ranger_recue(*ins[1:])
            elif g == 'semer':
                self.expr(ins[1])
                self.em('call rt_semer')
            elif g == 'r':
                if ins[1][0] == 'c' and len(ins[1][2]) <= len(VOL):
                    self.arguments(ins[1][2])           # récursion terminale : la pile ne grandit pas
                    self.em(*self.epilogue, f"jmp f_{ins[1][1]}")
                else:
                    self.expr(ins[1])
                    self.em(*self.epilogue, 'ret')
                return                                  # la suite du bloc est inaccessible
            elif g == 'q':
                self.expr(ins[1])
                self.em('mov ebx, eax', 'jmp rt_fin')
                return
            elif g in ('p', 'pt'):
                self.expr(ins[1])
                self.em('call rt_ecrire' if g == 'p' else 'call rt_octet')
            elif g == 'texte':
                nom = self.textes.setdefault(ins[1], f"rt_s{len(self.textes)}")
                self.em(f"mov esi, offset {nom}", f"mov edx, {len(ins[1])}", 'call rt_texte')
            elif g == 'j':
                self.em(f"jmp {sortie}")
                return
            elif g == 'tour':
                self.debut = self.etiq()
                self.etiq(self.debut)
                self.bloc(ins[1])
                return
            elif g == 'encore':
                self.em(f"jmp {self.debut}")
                return
            elif g == 'c':
                self.expr(ins)
            elif g == 'i' and ins[2] == [('j',)] and not ins[3]:
                self.sauter(ins[1], sortie, True)
            elif g == 'i' and self.sans_saut(ins):
                pass
            elif g == 'i' and not ins[2]:
                fin = self.etiq()
                self.sauter(ins[1], fin, True)
                self.bloc(ins[3] or [], sortie)
                self.etiq(fin)
            elif g == 'i':
                sinon = self.etiq()
                self.sauter(ins[1], sinon, False)
                self.bloc(ins[2], sortie)
                if ins[3]:
                    fin = self.etiq()
                    if not ins[2] or ins[2][-1][0] not in ('r', 'j', 'q', 'encore'):
                        self.em(f"jmp {fin}")
                    self.etiq(sinon)
                    self.bloc(ins[3], sortie)
                    sinon = fin
                self.etiq(sinon)
            else:                                       # w : test en bas de boucle
                corps, test, fin = self.etiq(), self.etiq(), self.etiq()
                self.em(f"jmp {test}")
                self.etiq(corps)
                self.bloc(ins[2], fin)
                self.etiq(test)
                self.sauter(ins[1], corps, True)
                self.etiq(fin)

    def sans_saut(self, ins):
        """`i COND t v X, a X, 1 t e` et `i COND t v X, Y t e` sans saut : quand COND est imprévisible,
        un saut mal deviné coûte plus que tout le reste. Rend False si ins n'a pas cette forme."""
        _, cond, alors, sinon = ins
        vrai = 0
        while cond[:2] == ('un', 'n'):
            cond, vrai = cond[2], 1 - vrai
        if sinon or len(alors) != 1 or alors[0][0] != 'v' or cond[0] != 'bin' or cond[1] not in COND:
            return False
        _, nom, e = alors[0]
        x, pas = self.simple(('nom', nom)), pas_constant(alors[0])
        if x not in R64:
            return False
        if pas in (1, -1):
            cc = self.comparer(*cond[1:])[vrai]
            self.em(f"set{cc} al", 'movzx eax, al', f"{'add' if pas == 1 else 'sub'} {x}, eax")
            return True
        # Si un indice de COND dépend de X, la copie ferait attendre le tour suivant : mieux vaut sauter.
        if any(lit(c, nom) for c in cond[2:] if c != ('nom', nom)):
            return False
        y = self.simple(e)
        if e[0] == 'z' and any(c[:3] == e[:3] for c in cond[2:]) and self.simple(e[2]) in R64:
            y = f"dword ptr [z_{e[1]} + {R64[self.simple(e[2])]}*4]"        # case que COND vient de lire
        if y is None or e[0] in ('adr', 'nombre'):      # une constante borne souvent un cumul : saut deviné
            return False
        cc = self.comparer(*cond[1:])[vrai]
        self.em(f"cmov{cc} {x}, {y}")
        return True

    def fonction(self, nom, params, locales, corps):
        self.out.append('')
        self.etiq('f_' + nom)
        par_pile, feuille = len(params) > len(VOL), not appelle(corps)
        arrivee = {} if par_pile else dict(zip(params, VOL))
        if arrivee and not feuille:                     # sorties anticipées, avant toute sauvegarde
            def immediate(ins):
                lues = {}
                usages(ins, 1, lues)
                return ins[0] == 'i' and not appelle(ins) and not lie(ins) and not any(affectees([ins])) \
                    and lues.keys() <= arrivee.keys()
            n = 0
            while n < len(corps) and immediate(corps[n]):
                n += 1
            self.places, self.epilogue = arrivee, []
            self.libres = [r for r in VOL if r not in arrivee.values()]
            self.bloc(corps[:n])
            corps = corps[n:]
        compte = {}
        usages(corps, 1, compte)
        self.places = dict(arrivee) if feuille else {}
        dispo = [r for r in VOL if r not in self.places.values()][:-1] if feuille else []
        dispo += SAUV
        a_placer = [v for v in sorted(compte, key=lambda v: -compte[v]) if v not in self.places]
        self.places.update(zip(a_placer, dispo))
        self.libres = [r for r in VOL if r not in self.places.values()]
        sauves = [r for r in SAUV if r in self.places.values()]
        sur_pile = a_placer[len(dispo):]
        haut = 8 * len(sur_pile)
        self.places.update((v, 8 * k) for k, v in enumerate(sur_pile))
        self.em(*(f"push {R64[r]}" for r in sauves), *[f"sub rsp, {haut}"] * bool(haut))
        self.epilogue = [f"add rsp, {haut}"] * bool(haut) + [f"pop {R64[r]}" for r in reversed(sauves)]
        for k, p in enumerate(params):                  # de l'endroit d'arrivée à la place définitive
            if p in compte and arrivee.get(p) != self.places[p]:
                src = arrivee.get(p)
                if par_pile:
                    src = f"dword ptr [rsp + {haut + 8 * (len(sauves) + len(params) - k)}]"
                dest = self.simple(('nom', p))
                if src not in R64 and dest not in R64:
                    self.em(f"mov eax, {src}")
                    src = 'eax'
                self.em(f"mov {dest}, {src}")
        # celles dont l'optimiseur a retiré toutes les affectations valent 0 aussi
        jamais = compte.keys() & set(locales) - {v for v, _ in affectees(corps)}
        for v in [*a_zero(corps, locales), *sorted(jamais)]:
            self.ranger(self.simple(('nom', v)), ('nombre', 0))
        self.bloc(corps)
        if not corps or corps[-1][0] not in ('r', 'q', 'tour'):
            self.em('xor eax, eax', *self.epilogue, 'ret')
        self.out += self.froid
        self.froid = []


def generer(prog, verif=True):
    gen = GenAsm(prog, verif)
    gen.etiq('_start')
    gen.em('call rt_debut')
    for nom, e in prog.init:
        gen.ranger(f"dword ptr [g_{nom}]", plier(e))
    gen.em('call f_MAIN', 'mov ebx, eax', 'jmp rt_fin')
    gen.out += gen.froid
    gen.froid = []
    fonctions = [(n, p, l, plier(c)) for n, p, l, c in prog.fonctions]
    appels = Appels(fonctions)
    for nom, params, locales, corps in fonctions:
        corps, acc = accumuler(nom, params, locales, corps, a_zero(corps, locales))
        corps, nouvelles = appels.corps(corps)
        nouvelles += acc
        corps = etaler(plier(corps))
        registres = len(SAUV) + (0 if appelle(corps) else len(VOL) - 1)
        gen.fonction(nom, params, locales, optimiser(corps, params, [*locales, *nouvelles], prog.tableaux, registres))
    return '\n'.join(['# Généré par bref.py. Assembler avec : as -o prog.o prog.s && ld -o prog prog.o',
                      '.intel_syntax noprefix', '.globl _start', '.text', *gen.out, '', RUNTIME,
                      '.section .rodata', *(f'n_{z}: .asciz "{z}"' for z in gen.noms),
                      *(f'{nom}: .ascii "{chaine(t)}"' for t, nom in gen.textes.items()),
                      '.bss', '.balign 64', *(f"g_{g}: .skip 4" for g in prog.globales),
                      *(f"z_{z}: .skip {4 * n}" for z, n in prog.tableaux.items()),
                      '.section .note.GNU-stack, "", @progbits', ''])


# Support d'exécution. Préserve rbx, rbp, r12-r15 (sauf juste avant de quitter).
RUNTIME = r"""# ---- support : entrées/sorties par appels système
rt_debut:                       # stdout est-il un terminal ? (ioctl TCGETS)
    mov eax, 16
    mov edi, 1
    mov esi, 0x5401
    mov edx, offset rt_tampon
    syscall
    test eax, eax
    sete byte ptr [rt_tty]
    ret

rt_fin:                         # quitte avec le code ebx
    call rt_vider
    mov edi, ebx
    mov eax, 231
    syscall

rt_vider:                       # écrit le tampon sur stdout
    mov esi, offset rt_tampon
    mov edx, [rt_pos]
1:  test edx, edx
    jz 2f
    mov edi, 1
    mov eax, 1
    syscall
    cmp rax, -4                 # EINTR : on recommence
    je 1b
    test rax, rax
    jle 2f
    add rsi, rax
    sub edx, eax
    jmp 1b
2:  mov dword ptr [rt_pos], 0
    ret

rt_nombre:                      # écrit eax en décimal à l'adresse rdi, avance rdi
    test eax, eax
    jns 1f
    mov byte ptr [rdi], 45
    inc rdi
    neg eax
1:  mov ecx, 10
    xor r9d, r9d
2:  xor edx, edx
    div ecx
    add edx, 48
    push rdx
    inc r9d
    test eax, eax
    jnz 2b
3:  pop rdx
    mov [rdi], dl
    inc rdi
    dec r9d
    jnz 3b
    ret

rt_ecrire:                      # affiche eax et un saut de ligne
    mov edi, [rt_pos]
    cmp edi, 65536 - 16
    jb 1f
    push rax
    call rt_vider
    pop rax
    xor edi, edi
1:  add rdi, offset rt_tampon
    call rt_nombre
    mov byte ptr [rdi], 10
    inc rdi
    sub rdi, offset rt_tampon
    mov [rt_pos], edi
    cmp byte ptr [rt_tty], 0
    jne rt_vider
    ret

rt_octet:                       # affiche l'octet al ; terminal : vide le tampon à chaque ligne
    mov edi, [rt_pos]
    cmp edi, 65536 - 16
    jb 1f
    push rax
    call rt_vider
    pop rax
    xor edi, edi
1:  mov [rt_tampon + rdi], al
    inc edi
    mov [rt_pos], edi
    cmp al, 10
    jne 2f
    cmp byte ptr [rt_tty], 0
    jne rt_vider
2:  ret

rt_texte:                       # affiche les edx octets situés à l'adresse rsi
1:  test edx, edx
    jz 2f
    mov al, [rsi]
    inc rsi
    dec edx
    push rsi
    push rdx
    call rt_octet
    pop rdx
    pop rsi
    jmp 1b
2:  ret

rt_car:                         # caractère suivant de stdin dans eax, -1 à la fin
    mov eax, [rt_lu]
    cmp eax, [rt_long]
    jb 2f
    call rt_vider
1:  xor eax, eax
    xor edi, edi
    mov esi, offset rt_entree
    mov edx, 65536
    syscall
    cmp rax, -4
    je 1b
    test rax, rax
    jle 3f
    mov [rt_long], eax
    xor eax, eax
2:  lea ecx, [rax + 1]
    mov [rt_lu], ecx
    movzx eax, byte ptr [rt_entree + rax]
    ret
3:  mov eax, -1
    ret

rt_lire:                        # lit un entier 32 bits dans eax
    xor r8d, r8d
1:  call rt_car                 # saute les blancs
    cmp eax, -1
    je 8f
    cmp eax, 32
    je 1b
    lea ecx, [rax - 9]
    cmp ecx, 5
    jb 1b
2:  mov [rt_mot + r8], al       # copie le mot (31 caractères au plus)
    inc r8d
    cmp r8d, 31
    je 3f
    call rt_car
    cmp eax, -1
    je 3f
    cmp eax, 32
    je 7f
    lea ecx, [rax - 9]
    cmp ecx, 5
    jae 2b
7:  dec dword ptr [rt_lu]       # le séparateur reste à lire
3:  mov byte ptr [rt_mot + r8], 0
    mov esi, offset rt_mot
    xor r9d, r9d                # r9d = 1 si négatif
    xor edx, edx
    movzx eax, byte ptr [rsi]
    cmp eax, 43
    je 4f
    cmp eax, 45
    jne 5f
    inc r9d
4:  inc rsi
5:  movzx eax, byte ptr [rsi]   # au moins un chiffre, puis rien d'autre
    sub eax, 48
    cmp eax, 9
    ja 9f
    lea rdx, [rdx + rdx*4]
    lea rdx, [rax + rdx*2]
    mov ecx, 0x80000001         # plafond : reste hors limites sans déborder
    cmp rdx, rcx
    cmova rdx, rcx
    inc rsi
    cmp byte ptr [rsi], 0
    jne 5b
    mov eax, 0x7fffffff
    add eax, r9d
    cmp rdx, rax
    ja 9f
    mov eax, edx
    test r9d, r9d
    jz 6f
    neg eax
6:  ret
8:  mov esi, offset rt_m_fin
    call rt_dire
    jmp rt_echec
9:  mov esi, offset rt_m_mot1
    call rt_dire
    mov esi, offset rt_mot
    call rt_dire
    mov esi, offset rt_m_mot2
    call rt_dire
rt_echec:
    mov ebx, 1
    jmp rt_fin

rt_semer:                       # fixe la suite de nombres au hasard : graine eax
    mov [rt_etat], eax
    mov dword ptr [rt_seme], 1
    ret

rt_hasard:                      # nombre au hasard de 0 à eax-1 (splitmix32), 0 si eax < 1
    push rax
    cmp dword ptr [rt_seme], 0
    jne 1f
    mov eax, 318                # getrandom
    mov edi, offset rt_etat
    mov esi, 4
    xor edx, edx
    syscall
    mov dword ptr [rt_seme], 1
1:  mov eax, [rt_etat]
    add eax, 0x9e3779b9
    mov [rt_etat], eax
    mov ecx, eax
    shr ecx, 16
    xor eax, ecx
    imul eax, 0x21f0aaad
    mov ecx, eax
    shr ecx, 15
    xor eax, ecx
    imul eax, 0x735a2d97
    mov ecx, eax
    shr ecx, 15
    xor eax, ecx
    pop rcx
    test ecx, ecx
    jle 2f
    mov ecx, ecx                # efface les 32 bits de poids fort
    imul rax, rcx
    shr rax, 32
    ret
2:  xor eax, eax
    ret

rt_dire:                        # écrit sur stderr la chaîne rsi terminée par 0
    xor edx, edx
1:  cmp byte ptr [rsi + rdx], 0
    je 2f
    inc rdx
    jmp 1b
2:  mov edi, 2
    mov eax, 1
    syscall
    ret

rt_dire_nombre:                 # écrit eax sur stderr
    mov edi, offset rt_mot
    call rt_nombre
    mov byte ptr [rdi], 0
    mov esi, offset rt_mot
    jmp rt_dire

rt_indice:                      # indice edi, taille esi, nom rdx, ligne ecx
    mov ebx, edi
    mov r12d, esi
    mov r13, rdx
    mov r14d, ecx
    call rt_vider
    mov esi, offset rt_m_ind1
    call rt_dire
    mov eax, r14d
    call rt_dire_nombre
    mov esi, offset rt_m_ind2
    call rt_dire
    mov eax, ebx
    call rt_dire_nombre
    mov esi, offset rt_m_ind3
    call rt_dire
    mov rsi, r13
    call rt_dire
    mov esi, offset rt_m_ind4
    call rt_dire
    mov eax, r12d
    call rt_dire_nombre
    mov esi, offset rt_m_ind5
    call rt_dire
    jmp rt_echec

.section .rodata
rt_m_fin:  .asciz "lecture : fin de l'entree\n"
rt_m_mot1: .asciz "lecture : entier 32 bits attendu, '"
rt_m_mot2: .asciz "' recu\n"
rt_m_ind1: .asciz "ligne "
rt_m_ind2: .asciz " : indice "
rt_m_ind3: .asciz " hors limites pour "
rt_m_ind4: .asciz " (taille "
rt_m_ind5: .asciz ")\n"
.bss
.balign 64
rt_tampon: .skip 65536
rt_entree: .skip 65536
rt_mot:    .skip 32
rt_pos:    .skip 4
rt_lu:     .skip 4
rt_long:   .skip 4
rt_etat:   .skip 4
rt_seme:   .skip 4
rt_tty:    .skip 1
"""

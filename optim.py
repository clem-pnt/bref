"""Optimisations sur l'arbre, avant gen_asm.

- Appels : une petite fonction sans locale est recopiée à la place de l'appel, y compris dans
  elle-même. Deux expressions en plus : ('si', condition, a, b) et ('soit', locale, valeur, e).
- Accumulateur : `r a X, c F...` dans F ajoute X à une locale et recommence F sans appel (de même
  avec m). ('tour', corps) est le corps de F, que ('encore',) reprend au début.
- Intervalles : bornes de chaque locale en tout point. Un indice prouvé bon perd sa vérification
  (sa ligne devient None), une division prouvée positive devient 'D' ou 'H'.
- Boucles : `m V, constante` devient une locale tenue à jour par des additions.
"""
MIN, MAX = -2**31, 2**31 - 1
TOUT = MIN, MAX
PROFONDEUR = 4                                  # au-delà, on renonce au point fixe précis
RECOPIES, PETITE, GROSSE = 3, 40, 400           # recopies emboîtées, taille d'une fonction recopiée, d'un corps


def borner(*valeurs):
    a, b = min(valeurs), max(valeurs)
    return (a, b) if MIN <= a and b <= MAX else TOUT


def tronquer(a, d):
    q = abs(a) // abs(d)
    return q if (a < 0) == (d < 0) else -q


def unir(e, f):
    if e is None or f is None:
        return f if e is None else e
    return {v: (min(e[v][0], f[v][0]), max(e[v][1], f[v][1])) for v in e}


def modifiees(noeud, trouve):
    if isinstance(noeud, list):
        for x in noeud:
            modifiees(x, trouve)
    elif isinstance(noeud, tuple):
        if noeud[0] == 'v':
            trouve.add(noeud[1])
        elif noeud[0] in ('i', 'w', 'tour'):
            for x in noeud[1:]:
                modifiees(x, trouve)
    return trouve


# -------------------------------------------------------------- accumulateur
def lit(e, nom):
    return isinstance(e, (tuple, list)) and (e[:2] == ('nom', nom) or any(lit(x, nom) for x in e))


def retours(instrs):
    for ins in instrs or []:
        if ins[0] == 'r':
            yield ins[1]
        elif ins[0] in ('i', 'w'):
            for bloc in ins[2:]:
                yield from retours(bloc)


class Accumulateur:
    def __init__(self, nom, params):
        self.nom, self.params, self.nouvelles = nom, params, ['@acc']

    def finit(self, e, op):
        """e est-elle, à des `op` près, un appel de la fonction à elle-même ?"""
        return e[:2] == ('c', self.nom) or e[:2] == ('bin', op) and (
            self.finit(e[3], op) or self.finit(e[2], op) and pure(e[3]))

    def retour(self, e, op):
        acc = 'nom', '@acc'
        if not self.finit(e, op):
            return [('r', ('bin', op, acc, e))]
        if e[0] == 'bin':
            x, y = e[2:] if self.finit(e[3], op) else (e[3], e[2])
            return [('v', '@acc', ('bin', op, acc, x)), *self.retour(y, op)]
        avant, apres = [], []
        for k, (p, a) in enumerate(zip(self.params, e[2])):
            if a == ('nom', p):
                continue
            if any(lit(b, p) for b in e[2][k + 1:]):    # encore lu par un argument suivant
                t = f'@p{k}'
                self.nouvelles += [t] * (t not in self.nouvelles)
                avant.append(('v', t, a))
                apres.append(('v', p, ('nom', t)))
            else:
                avant.append(('v', p, a))
        return [*avant, *apres, ('encore',)]

    def bloc(self, instrs, op):
        neuf = []
        for ins in instrs:
            if ins[0] == 'r':
                neuf += self.retour(ins[1], op)
            elif ins[0] in ('i', 'w'):
                neuf.append((*ins[:2], *(b and self.bloc(b, op) for b in ins[2:])))
            else:
                neuf.append(ins)
        return neuf


def accumuler(nom, params, locales, corps, zeros):
    """Rend (corps, nouvelles locales). zeros : locales à remettre à 0 à chaque tour."""
    r = list(retours(corps))
    a = Accumulateur(nom, params)
    for op in 'am':
        if any(e[0] == 'bin' and a.finit(e, op) for e in r) and not any(e[0] == 'c' and e[1] != nom for e in r):
            n = 0                                       # les sorties immédiates restent aussi devant
            while n < len(corps) and corps[n][0] == 'i' and not corps[n][3] and len(corps[n][2]) == 1 \
                    and corps[n][2][0][0] == 'r' and pure(corps[n][1]) and pure(corps[n][2][0][1]):
                n += 1
            tour = [('v', v, ('nombre', 0)) for v in zeros] + a.bloc(corps, op)
            if not corps or corps[-1][0] not in 'rq':
                tour += a.retour(('nombre', 0), op)
            return [*corps[:n], ('v', '@acc', ('nombre', int(op == 'm'))), ('tour', tour)], a.nouvelles
    return corps, []


# -------------------------------------------------------------------- appels
def taille(noeud):
    return 1 + sum(map(taille, noeud)) if isinstance(noeud, (list, tuple)) else 0


def pure(e):
    """Sans effet, sans arrêt possible, et ne lit que des locales."""
    return e[0] in ('nombre', 'nom') or e[0] == 'un' and pure(e[2]) or \
        e[0] == 'bin' and e[1] not in 'dhDH' and pure(e[2]) and pure(e[3])


def en_expression(params, locales, corps):
    """Le corps `i C t r A t e ... r B t` vu comme une expression, ou None."""
    if locales or any(p[0] == '@' for p in params) or taille(corps) > PETITE:
        return None
    if not corps:
        return 'nombre', 0
    ins = corps[0]
    if ins[0] == 'r':
        return ins[1]
    if ins[0] == 'i' and not ins[3] and len(ins[2]) == 1 and ins[2][0][0] == 'r':
        suite = en_expression(params, locales, corps[1:])
        return suite and ('si', ins[1], ins[2][0][1], suite)


class Appels:
    def __init__(self, fonctions):
        self.fonctions = {}                     # nom -> (paramètres, expression)
        for nom, params, locales, corps in fonctions:
            e = en_expression(params, locales, corps)
            if e:
                self.fonctions[nom] = params, e
        self.nouvelles, self.reste = [], 0

    def expr(self, e, prof=0):
        if isinstance(e, list):
            return [self.expr(x, prof) for x in e]
        if not isinstance(e, tuple):
            return e
        e = tuple(self.expr(x, prof) for x in e)
        if e[0] != 'c' or e[1] not in self.fonctions or prof >= RECOPIES:
            return e
        params, corps = self.fonctions[e[1]]
        if self.reste < taille(corps):
            return e
        self.reste -= taille(corps)
        valeurs, avant = {}, []
        for p, a in zip(params, e[2]):
            if not (a[0] in ('nombre', 'nom') or a[0] == 'bin' and a[1] in 'as'
                    and a[2][0] == 'nom' and a[3][0] == 'nombre'):
                t = f"@i{len(self.nouvelles)}"
                self.nouvelles.append(t)
                avant.append((t, a))
                a = 'nom', t
            valeurs[p] = a
        e = self.expr(self.placer(corps, valeurs), prof + 1)
        for t, a in reversed(avant):
            e = 'soit', t, a, e
        return e

    def placer(self, e, valeurs):
        if isinstance(e, list):
            return [self.placer(x, valeurs) for x in e]
        if not isinstance(e, tuple):
            return e
        return valeurs[e[1]] if e[0] == 'nom' else tuple(self.placer(x, valeurs) for x in e)

    def bloc(self, instrs):
        neuf = []
        for ins in instrs:
            if ins[0] == 'c' or ins[0] == 'r' and ins[1][0] == 'c':     # garde la récursion terminale
                c = ins if ins[0] == 'c' else ins[1]
                c = 'c', c[1], self.expr(c[2])
                neuf.append(c if ins[0] == 'c' else ('r', c))
            elif ins[0] == 'tour':
                neuf.append(('tour', self.bloc(ins[1])))
            elif ins[0] in ('i', 'w'):
                neuf.append((ins[0], self.expr(ins[1]), *(b and self.bloc(b) for b in ins[2:])))
            else:
                neuf.append(tuple(self.expr(x) for x in ins))
        return neuf

    def corps(self, instrs):
        """Rend le corps et ses nouvelles locales."""
        self.nouvelles, self.reste = [], GROSSE
        return self.bloc(instrs), self.nouvelles


def etaler(instrs):
    """Après les recopies, `S = S + (si C, A, B)` devient `i C ... S = S + A ... y ... S = S + B`,
    et `S = S + (A + B)` deux additions : moins de résultats à mettre de côté."""
    neuf = []
    for ins in instrs or []:
        g = ins[0]
        if g in ('i', 'w'):
            neuf.append((*ins[:2], *(b and etaler(b) for b in ins[2:])))
        elif g == 'tour':
            neuf.append(('tour', etaler(ins[1])))
        elif g in ('v', 'r'):
            cumul = g == 'v' and ins[2][0] == 'bin' and ins[2][1] in 'am' and ins[2][2] == ('nom', ins[1]) \
                and not lit(ins[2][3], ins[1])
            e = ins[2][3] if cumul else ins[-1]
            refaire = lambda x: (*ins[:-1], (*ins[2][:3], x) if cumul else x)
            if e[0] == 'soit':
                neuf += etaler([('v', *e[1:3]), refaire(e[3])])
            elif e[0] == 'si':
                neuf.append(('i', e[1], etaler([refaire(e[2])]), etaler([refaire(e[3])])))
            elif cumul and e[:2] == ins[2][:2]:
                neuf += etaler([refaire(e[2]), refaire(e[3])])
            elif not (cumul and e == ('nombre', int(ins[2][1] == 'm'))):
                neuf.append(ins)
        else:
            neuf.append(ins)
    return neuf


# --------------------------------------------------------------- intervalles
class Intervalles:
    """env : locale -> (min, max), ou None quand le point est inaccessible.
    env['!' + locale] vaut (1, 1) quand on la sait différente de 0."""
    def __init__(self, tableaux):
        self.tableaux, self.prof = tableaux, 0

    # Rend (expression réécrite, intervalle)
    def expr(self, e, env):
        g = e[0]
        if g == 'nombre':
            v = (e[1] + 2**31) % 2**32 - 2**31
            return e, (v, v)
        if g == 'nom':
            return e, env.get(e[1], TOUT)
        if g == 'gk':
            return e, (-1, 255)
        if g == 'jet':
            x, (_, b) = self.expr(e[1], env)
            return ('jet', x), (0, max(b - 1, 0))
        if g == 'c':
            return ('c', e[1], [self.expr(a, env)[0] for a in e[2]]), TOUT
        if g == 'z':
            return ('z', e[1], *self.indice(e[1], e[2], e[3], env)), TOUT
        if g == 'zp':
            return (*e[:2], self.expr(e[2], env)[0], *e[3:]), TOUT
        if g == 'soit':
            x, bornes = self.expr(e[2], env)
            y, bornes = self.expr(e[3], {**env, e[1]: bornes})
            return ('soit', e[1], x, y), bornes
        if g == 'si':
            cond = self.expr(e[1], env)[0]
            oui, non = self.sachant(e[1], True, env), self.sachant(e[1], False, env)
            if cond[0] == 'nombre':
                return self.expr(e[2 if cond[1] else 3], (oui if cond[1] else non) or env)
            x, (a, b) = self.expr(e[2], oui or env)
            y, (c, d) = self.expr(e[3], non or env)
            return ('si', cond, x, y), (min(a, c), max(b, d))
        if g == 'un':
            x, (a, b) = self.expr(e[2], env)
            if e[1] == 'n' and pure(x) and (self.non_nul(x, env) or not a <= 0 <= b or a == b):
                return ('nombre', int(a == b == 0)), (int(a == b == 0),) * 2
            return ('un', e[1], x), borner(-a, -b) if e[1] == 'u' else (0, 1)
        if g == 'bin':
            return self.binaire(e, env)
        return e, TOUT

    def binaire(self, e, env):
        op = e[1]
        x, (a, b) = self.expr(e[2], env)
        if op in 'bo':
            y, _ = self.expr(e[3], self.sachant(e[2], op == 'b', env) or env)
            return ('bin', op, x, y), (0, 1)
        y, (c, d) = self.expr(e[3], env)
        neuf = 'bin', op, x, y
        if op == 'a':
            return neuf, borner(a + c, b + d)
        if op == 's':
            return neuf, borner(a - d, b - c)
        if op == 'm':
            return neuf, borner(a * c, a * d, b * c, b * d)
        if op not in 'dh':
            loin = b < c or d < a
            sur = {'l': 1 if b < c else 0 if a >= d else None,
                   'q': 0 if loin else None, 'x': 1 if loin else None}[op]
            if op in 'qx' and (y == ('nombre', 0) and self.non_nul(x, env) or x == ('nombre', 0) and self.non_nul(y, env)):
                sur = int(op == 'x')
            if sur is not None and pure(x) and pure(y):
                return ('nombre', sur), (sur, sur)
            return neuf, (0, 1)
        if c != d or c in (0, -1):
            return neuf, TOUT
        if a >= 0:
            neuf = 'bin', op.upper(), x, y
        if op == 'd':
            return neuf, borner(tronquer(a, c), tronquer(b, c))
        m = abs(c) - 1
        return neuf, (max(a, -m) if a < 0 else 0, min(b, m) if b > 0 else 0)

    def non_nul(self, e, env):
        return e[0] == 'nom' and env.get('!' + e[1]) == (1, 1)

    def indice(self, nom, e, ligne, env):
        x, (a, b) = self.expr(e, env)
        if not 0 <= a <= b < self.tableaux[nom]:
            return x, ligne
        if x[0] == 'bin' and x[1] in 'as':
            v, c = x[2:]
            if v[0] == 'nombre' and x[1] == 'a':
                v, c = c, v
            if v[0] == 'nom' and c[0] == 'nombre' and env.get(v[1], TOUT)[0] >= 0 and abs(c[1]) < 2**28:
                return ('dec', v, c[1] if x[1] == 'a' else -c[1]), None
        return x, None

    def sachant(self, e, si, env):
        """L'environnement quand la valeur de vérité de e est `si`."""
        if env is None:
            return None
        if e[0] == 'nombre':
            return env if bool(e[1]) == si else None
        if e[0] == 'nom':
            return self.sachant(('bin', 'x', e, ('nombre', 0)), si, env)
        if e[0] == 'un' and e[1] == 'n':
            return self.sachant(e[2], not si, env)
        if e[0] != 'bin' or e[1] not in 'bolqx':
            return env
        _, op, x, y = e
        if op in 'bo':
            if (op == 'b') == si:
                return self.sachant(y, si, self.sachant(x, si, env))
            return unir(self.sachant(x, si, env), self.sachant(y, si, self.sachant(x, not si, env)))
        (a, b), (c, d) = self.expr(x, env)[1], self.expr(y, env)[1]
        if op == 'l' and si:
            b, c = min(b, d - 1), max(c, a + 1)
        elif op == 'l':
            a, d = max(a, c), min(d, b)
        elif (op == 'q') == si:
            a = c = max(a, c)
            b = d = min(b, d)
        else:                                   # différents : on rogne un bout
            if c == d:
                a, b = a + (a == c), b - (b == c)
            elif a == b:
                c, d = c + (c == a), d - (d == a)
        if a > b or c > d:
            return None
        env = dict(env)
        for v, bornes in ((x, (a, b)), (y, (c, d))):
            if v[0] == 'bin' and v[1] in 'as' and v[2][0] == 'nom' and v[3][0] == 'nombre':
                n = v[3][1] if v[1] == 'a' else -v[3][1]        # V + n : bornes de V, s'il n'y a pas débordement
                a, b = env.get(v[2][1], TOUT)
                if a + n < MIN or b + n > MAX:
                    continue
                v, bornes = v[2], (max(a, bornes[0] - n), min(b, bornes[1] - n))
                if bornes[0] > bornes[1]:
                    return None
            if v[0] == 'nom' and v[1] in env:
                if (op == 'x') == si and op in 'qx' and ('nombre', 0) in (x, y):
                    env['!' + v[1]] = 1, 1
                if self.non_nul(v, env):
                    bornes = bornes[0] + (bornes[0] == 0), bornes[1] - (bornes[1] == 0)
                    if bornes[0] > bornes[1]:
                        return None
                env[v[1]] = bornes
        return env

    def bloc(self, instrs, env, sorties):
        """Rend (instructions réécrites, environnement à la fin)."""
        neuf = []
        for k, ins in enumerate(instrs):
            if env is None:
                return neuf + instrs[k:], None
            g = ins[0]
            if g == 'v':
                x, bornes = self.expr(ins[2], env)
                ins = 'v', ins[1], x
                env = {**env, ins[1]: bornes, '!' + ins[1]: (int(not bornes[0] <= 0 <= bornes[1]), 1)}
            elif g == 'vg':
                ins = 'vg', ins[1], self.expr(ins[2], env)[0]
            elif g == 'vz':
                ins = 'vz', ins[1], *self.indice(*ins[1:4], env), self.expr(ins[4], env)[0]
            elif g == 'vzp':
                ins = *ins[:2], self.expr(ins[2], env)[0], *ins[3:6], self.expr(ins[6], env)[0]
            elif g == 'c':
                ins = self.expr(ins, env)[0]
            elif g in ('p', 'pt', 'semer', 'r', 'q'):
                ins = g, self.expr(ins[1], env)[0]
                env = None if g in 'rq' else env
            elif g == 'j':
                sorties.append(env)
                env = None
            elif g == 'i':
                cond = self.expr(ins[1], env)[0]
                if cond[0] == 'nombre':                 # branche connue d'avance
                    suite, env = self.bloc((ins[2] if cond[1] else ins[3]) or [], env, sorties)
                    neuf += suite
                    continue
                oui, a = self.bloc(ins[2], self.sachant(ins[1], True, env), sorties)
                non, b = ins[3], self.sachant(ins[1], False, env)
                if non:
                    non, b = self.bloc(non, b, sorties)
                ins, env = ('i', cond, oui, non), unir(a, b)
            elif g == 'w':
                ins, env = self.boucle(ins, env)
            elif g == 'encore':
                env = None
            elif g == 'tour':                           # comme à l'entrée d'une fonction : on ne sait rien
                ins, env = ('tour', self.bloc(ins[1], dict.fromkeys(env, TOUT), [])[0]), None
            neuf.append(ins)
        return neuf, env

    def boucle(self, ins, env):
        self.prof += 1
        tour = lambda tete: self.bloc(ins[2], self.sachant(ins[1], True, tete), [])[1]
        tete = env
        if self.prof > PROFONDEUR:
            mod = modifiees(ins[2], set()) & env.keys()
            tete = {**env, **dict.fromkeys(mod, TOUT), **{'!' + v: (0, 1) for v in mod}}
        else:
            while True:                         # une borne qui bouge part à l'infini
                apres = unir(tete, tour(tete))
                if apres == tete:
                    break
                tete = {v: (a if apres[v][0] == a else MIN, b if apres[v][1] == b else MAX)
                        for v, (a, b) in tete.items()}
            tete = unir(env, tour(tete))        # puis la condition de boucle resserre
        sorties = []
        cond = self.expr(ins[1], tete)[0]
        corps, _ = self.bloc(ins[2], self.sachant(ins[1], True, tete), sorties)
        env = self.sachant(ins[1], False, tete)
        for s in sorties:
            env = unir(env, s)
        self.prof -= 1
        return ('w', cond, corps), env


# ------------------------------------------------------------------- boucles
def pas_constant(ins):
    """Pour `v V, V + c` : c, sinon None."""
    v, e = ins[1:]
    if e[0] == 'bin' and e[1] in 'as' and e[2] == ('nom', v) and e[3][0] == 'nombre':
        return e[3][1] if e[1] == 'a' else -e[3][1]
    if e[0] == 'bin' and e[1] == 'a' and e[3] == ('nom', v) and e[2][0] == 'nombre':
        return e[2][1]


class Boucles:
    def __init__(self, places):
        self.places, self.nb = places, 0        # registres encore libres

    def produits(self, noeud, trouve):
        """Les `V * constante` lus dans la boucle."""
        if isinstance(noeud, (list, tuple)):
            if len(noeud) == 4 and noeud[:2] == ('bin', 'm'):
                for v, c in (noeud[2:], noeud[:1:-1]):
                    if v[0] == 'nom' and v[1][:2] != '@i' and c[0] == 'nombre' and c[1] & (c[1] - 1):
                        trouve.setdefault((v[1], c[1]), noeud)
            for x in noeud:
                self.produits(x, trouve)
        return trouve

    def pas(self, noeud, v):
        """Les pas de V dans la boucle ; contient None si V y change autrement."""
        r = set()
        for ins in noeud or []:
            if ins[0] == 'v' and ins[1] == v:
                r.add(pas_constant(ins))
            elif ins[0] in ('i', 'w'):
                for bloc in ins[2:]:
                    r |= self.pas(bloc, v)
        return r

    def remplacer(self, noeud, v, c, t):
        if isinstance(noeud, list):
            neuf = []
            for x in noeud:
                neuf.append(self.remplacer(x, v, c, t))
                if isinstance(x, tuple) and x[:2] == ('v', v):
                    n = (pas_constant(x) * c + 2**31) % 2**32 - 2**31
                    neuf.append(('v', t, ('bin', 'a', ('nom', t), ('nombre', n))))
            return neuf
        if not isinstance(noeud, tuple):
            return noeud
        if noeud in (('bin', 'm', ('nom', v), ('nombre', c)), ('bin', 'm', ('nombre', c), ('nom', v))):
            return 'nom', t
        return tuple(self.remplacer(x, v, c, t) for x in noeud)

    def bloc(self, instrs):
        neuf = []
        for ins in instrs:
            if ins[0] == 'tour':
                ins = 'tour', self.bloc(ins[1])
            elif ins[0] == 'i':
                ins = 'i', ins[1], self.bloc(ins[2]), ins[3] and self.bloc(ins[3])
            elif ins[0] == 'w':
                for (v, c), produit in self.produits(ins, {}).items():
                    if self.places > 0 and None not in self.pas(ins[2], v):
                        self.places -= 1
                        self.nb += 1
                        t = f"@m{self.nb}"
                        neuf.append(('v', t, produit))
                        ins = self.remplacer(ins, v, c, t)
                ins = 'w', ins[1], self.bloc(ins[2])
            neuf.append(ins)
        return neuf


# --------------------------------------------------------------- temporaires
def partager(corps):
    """Donne le même nom, donc le même registre, aux valeurs d'arguments (@i...) qui ne servent
    jamais en même temps. Chacune n'est affectée qu'une fois, avant ses lectures."""
    vie, numero = {}, [0]                       # nom -> [instruction de naissance, de dernière lecture]

    def noter(e):
        if isinstance(e, (tuple, list)):
            if len(e) > 1 and e[0] in ('nom', 'v', 'soit') and e[1][:2] == '@i':
                vie.setdefault(e[1], [2 * numero[0] + (e[0] == 'v'), 0])[1] = 2 * numero[0] + (e[0] == 'v')
            for x in e:
                noter(x)

    def parcourir(instrs):
        for ins in instrs or []:
            numero[0] += 1
            if ins[0] in ('i', 'w', 'tour'):
                noter(ins[1] if ins[0] != 'tour' else ())
                for bloc in ins[1 if ins[0] == 'tour' else 2:]:
                    parcourir(bloc)
            else:
                noter(ins)

    parcourir(corps)
    noms, libre = {}, []                        # libre[k] : fin de vie de l'occupant de @ik
    for nom, (debut, fin) in sorted(vie.items(), key=lambda x: x[1]):
        k = next((k for k, f in enumerate(libre) if f < debut), len(libre))
        libre[k:k + 1] = [max(debut, fin)]
        noms[nom] = f'@i{k}'

    def renommer(e):
        if isinstance(e, str):
            return noms.get(e, e)
        return type(e)(renommer(x) for x in e) if isinstance(e, (tuple, list)) else e
    return renommer(corps)


def optimiser(corps, params, locales, tableaux, registres):
    env = {**dict.fromkeys(locales, (0, 0)), **dict.fromkeys(params, TOUT)}
    noms = len(env)
    env.update({'!' + v: (0, 1) for v in env})
    corps, _ = Intervalles(tableaux).bloc(corps, env, [])
    return partager(Boucles(registres - noms).bloc(corps))

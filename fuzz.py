#!/usr/bin/env python3
"""Compare C, code machine (et ses octets à ceux de GNU as) et brefc sur des programmes aléatoires : python3 fuzz.py [nombre] [graine]"""
import os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import amorce, gen_elf, bref

ENTREE = ' '.join(str(random.Random(0).randint(-2**31, 2**31 - 1)) for _ in range(5000))
CONSTS = [0, 1, 2, 3, 7, 10, 255, 65536, 2**31 - 1, 'KA', 'KB', 'KC', 'KD']


class Alea:
    def __init__(self, graine):
        self.r, self.fonctions = random.Random(graine), [('IDX', 'n')]

    def expr(self, p):
        r = self.r
        if p <= 0 or r.random() < .15:
            choix = r.random()
            if choix < .45 and self.vars:
                return r.choice(self.vars)
            if choix < .65:
                return 'g' + r.choice('AB')
            return str(r.choice(CONSTS)) if self.feuille or r.random() < .7 else r.choice(['k', 'gk', 'cINC', 'cINC', 'j7'])
        g = r.choice('asmasmdhlqxbonuzzcc' + 'j' * (not self.feuille))
        if g in 'nuj':
            return g + self.expr(p - 1)
        if g in 'dh':                                   # jamais 0 ni -1
            return self.app(g, self.expr(p - 1), r.choice(['1', '2', '3', '7', '10', '16', '641', '1000000007', '2147483647', 'u2', 'u5', 'KA', 'KB', 'KC', 'u1000', 'su2147483647,1', 'a1qgA,0']))
        if g == 'z':
            return self.indice(p)
        if g == 'c':
            if self.feuille or self.boucle or self.appels <= 0:
                return 'g' + r.choice('AB')
            self.appels -= 1
            return self.appel(p - 1)
        return self.app(g, self.expr(p - 1), self.expr(p - 1))

    def app(self, tete, *args):
        out = tete
        for a in args:
            out += (',' if out[-1].isalnum() and not out[-1].islower() and not a[0].islower() else '') + a
        return out

    def appel(self, p):
        nom, genres = self.r.choice(self.fonctions)
        return self.app('c' + nom, *['z' + self.r.choice(self.tabs) if g == 'z' 
                                    else self.app('h', self.expr(p), '7') if g == 'p' else self.expr(p) for g in genres])

    def indice(self, p):
        r, z = self.r.random(), 'z' + self.r.choice(self.tabs)
        if r < .02:                                     # parfois hors limites
            return self.app(z, self.expr(p - 1))
        if r < .3:
            return z + ',' + str(self.r.randint(0, 6))
        compteurs = [v for v in self.vars if v[0] == 'C']
        if r < .6 and compteurs:                        # indices de boucle, au bord des tableaux
            c, n = self.r.choice(compteurs), str(self.r.randint(0, 3))
            return self.app(z, self.r.choice([c, f'a{c},{n}', f's{c},{n}', f'a{n},{c}', f'm{c},{n}', f'am{c},3,{c}', f'h{c},4', f'd{c},2']))
        if self.feuille:
            return self.app(z, self.app('b', self.expr(p - 1), self.expr(p - 1)))
        return self.app(z, self.app('cIDX', self.expr(p - 1)))

    def instr(self, p):
        r, g = self.r, self.r.choice('vvvggzziiw' if self.feuille and p > 0 else 'vvvggz' if self.feuille else 'vvvggzzpiiwc')
        if g == 'v':
            nom = r.choice(['X', 'Y', 'Z', 'U', 'V', 'W', 'P', 'Q'])
            s = self.app('v' + nom, self.expr(3)) + 't'
            if nom in self.vars and r.random() < .3:        # vX,sY,X : la cible est aussi l'opérande de droite
                s = self.app('v' + nom, self.app(r.choice('asmlqxbo'), self.expr(1), nom)) + 't'
            self.vars += [nom] * (nom not in self.vars)
            return s
        if g == 'g':
            return self.app('vg' + r.choice('AB'), self.expr(3)) + 't'
        if g == 'z':
            return self.app('v' + self.indice(3), self.expr(3)) + 't'
        if g == 'p' or p <= 0 and not self.feuille:
            if r.random() < .2:
                return 'p"' + ''.join(r.choices(['a', 'Z', '7', ' ', '#', ',', '?', '%', 'é', '€', '\\n', '\\"', '\\\\'], k=r.randint(0, 9))) + '"t'
            return r.choice(['p', 'p', 'pt']) + self.expr(4) + 't'
        if g == 'c':
            if self.boucle:
                return 'pgAt'
            return self.appel(2) + 't'
        if g == 'i':
            if r.random() < .03:
                return 'i' + self.expr(3) + 'tq' + self.expr(2) + 'te'
            if self.vars and r.random() < .35:              # compteur, minimum, maximum
                nom, autre = r.choice([v for v in self.vars if v[0] != 'C'] or ['X']), self.expr(r.choice([0, 1, 1, 2]))
                if nom in self.vars:
                    cond = self.app(r.choice(['l', 'l', 'q', 'x', 'nl', 'nq']), *r.sample([autre, r.choice([nom, self.expr(1)])], 2))
                    suite = r.choice([f'v{nom},a{nom},1', f'v{nom},s{nom},1', self.app('v' + nom, autre), self.app('v' + nom, autre)])
                    return f"i{cond}t{suite}t" + r.choice(['', '', 'y' + self.app('v' + nom, self.expr(1)) + 't']) + 'e'
            s = 'i' + self.expr(3) + 't' + self.bloc(p - 1)
            while r.random() < .35:
                s += 'o' + self.expr(2) + 't' + self.bloc(p - 1)
            return s + ('y' + self.bloc(p - 1) if r.random() < .5 else '') + 'e'
        self.nb += 1
        self.boucle += 1
        c = f"C{self.nb}"
        cond = f"l{c},{r.randint(1, 5)}"
        if r.random() < .5:
            cond = self.app('b', cond, r.choice([f"x{c},3", self.app('o1', self.expr(1)), self.expr(2)]))
        s = f"v{c},0tw{cond}t"
        s += f"v{c},a{c},1t" + self.bloc(p - 1)
        s += ('i' + self.expr(2) + 't' + r.choice(['', f'v{c},{r.randint(3, 12)}t']) + 'jte' if r.random() < .4 else '') + self.bloc(p - 1) + 'e'
        self.boucle -= 1
        self.vars.append(c)
        return s

    def bloc(self, p):
        return ''.join(self.instr(p) for _ in range(self.r.randint(1, 3)))

    def programme(self):
        out = 'kKA,u3tkKB,mKA,KAtzT,sKB,2tzR,KBtkKC,su2147483647,1tvgA,5tvgB,u9tfIDX,XtvX,hX,7tilX,0tvX,aX,7terXtefINCtvgA,agA,1tvgB,sgB,gAtrgBte'
        for k in range(4):                              # petites fonctions, recopiées par optim.py ; F.. impaires : récursives
            self.vars, self.tabs, self.feuille = ['N', 'A', 'B'][:self.r.randint(1, 3)], ['T', 'R'], self.r.random() < .6
            self.boucle, self.nb, self.appels = 0, 0, 1
            nom, genres = f'G{k}', 'p' * (k % 2) + 'n' * (len(self.vars) - k % 2)
            out += self.app('f' + nom, *self.vars) + 't'
            out += self.app('il', 'N', '1') + 'tr' + self.expr(2) + 'te' if k % 2 else ''
            out += ''.join('i' + self.expr(1) + 'tr' + self.expr(2) + 'te' for _ in range(self.r.randint(0, 1)))
            fin = self.expr(2)
            if k % 2:
                for _ in range(self.r.randint(1, 2)):
                    c = self.app('c' + nom, 's' + self.app('N', self.r.choice('12')), *[self.expr(1) for _ in self.vars[1:]])
                    fin = self.app(self.r.choice('aaammsbo'), *self.r.sample([c, fin], 2)) if self.r.random() < .75 else c
            out += 'r' + fin + 'te'
            self.fonctions.append((nom, genres))
        for k in range(2):                              # récursives, avec des tableaux et plus de paramètres
            self.vars = ['N', 'A', 'B', 'D', 'E', 'G', 'H'][:self.r.randint(1, 7)]
            recus = self.r.sample(['T', 'S'], self.r.choice([0, 0, 1, 2]))
            params = self.vars + ['z' + t for t in recus]
            self.r.shuffle(params)
            self.tabs, self.feuille = sorted({'T', 'R', *recus}), True
            self.boucle, self.nb = 0, 0
            nom, args = f'L{k}', list(self.vars)
            appel = lambda: self.app('c' + nom, *['z' + self.r.choice(self.tabs) if p[0] == 'z' else
                                                  self.app('s', 'N', self.r.choice('12')) if p == 'N' else
                                                  self.r.choice(args) if self.r.random() < .5 else self.expr(1) for p in params])
            out += self.app('f' + nom, *params) + 't'
            sorties = [self.app('il', 'N', '1') + 'tr' + self.expr(1) + 'te']
            sorties += ['i' + self.expr(2) + 'tr' + (self.expr(1) if self.r.random() < .7 else appel()) + 'te'] * self.r.randint(0, 1)
            out += ''.join(sorties) + ''.join(self.instr(1) for _ in range(self.r.randint(0, 2)))
            if self.r.random() < .4:
                out += 'i' + self.expr(2) + 'tr' + self.r.choice([appel(), self.app('a', self.expr(1), appel())]) + 'te'
            fin = appel()
            for _ in range(self.r.randint(0, 2)):
                fin = self.app(self.r.choice('aaaas'), *self.r.sample([self.expr(1), fin], 2))
            if self.r.random() < .3:
                fin = self.app('a', appel(), fin)
            out += 'r' + fin + 'te'
            self.fonctions.append((nom, ''.join('z' if p[0] == 'z' else 'p' if p == 'N' else 'n' for p in params)))
        self.vars, self.tabs, self.feuille = [], ['T', 'R'], True
        nom, genres = self.r.choice(self.fonctions)
        out += 'fSEMth5tr0tevgD,cSEMt'                      # la suite de j est fixée avant la première globale calculée
        out += self.app('vgC', self.app('c' + nom, *['zT' if g == 'z' else str(self.r.randint(0, 6)) for g in genres])) + 't'
        for k in range(6):
            n = self.r.randint(0, 7) if k < 5 else 0
            nom = f"F{k}" if k < 5 else 'MAIN'
            self.vars = ['X', 'Y', 'P1', 'P2', 'P3', 'P4', 'P5'][:n]
            self.boucle, self.nb, self.appels = 0, 0, 3
            self.feuille = k < 5 and self.r.random() < .4       # sans appel ni entrée/sortie
            # paramètres mêlés : nombres et tableaux (zT masque alors le tableau T du fichier)
            recus = self.r.sample(['T', 'S'], self.r.choice([0, 0, 1, 2])) if k < 5 else []
            params = self.vars + ['z' + t for t in recus]
            self.r.shuffle(params)
            self.tabs = sorted({'T', 'R', *recus})
            genres = ''.join('z' if p[0] == 'z' else 'n' for p in params)
            out += self.app('f' + nom, *params) + 't' + ('h5t' if k == 5 else '')
            if self.vars and self.r.random() < .4:             # sortie anticipée, comme FACT
                out += 'i' + self.expr(2) + 't' + self.r.choice(['', 'vgA,3t']) + 'r' + self.expr(1) + 'te'
            out += 'pgCt' * (k == 5) + ''.join(self.instr(2) for _ in range(self.r.randint(2, 6))) + 'r' + self.expr(4) + 'te'
            self.fonctions.append((nom, genres))
        return out + 'kKD,obKA,0lKC,KAt'


ATELIER = tempfile.TemporaryDirectory()
BREFC = os.path.join(ATELIER.name, 'brefc')                 # compilé par lui-même


def preparer():
    if not os.path.exists(BREFC):
        amorce.amorcer(BREFC)


def pool():                             # des processus : avec des threads, un exécutable en cours
    return ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2), get_context('fork'))  # d'écriture bloque son lancement


def memes_octets(s, d):
    """gen_elf doit produire les mêmes octets que as + ld aux mêmes adresses."""
    code, rodata, _, _, debut = gen_elf.assembler(s)
    objet, lie = os.path.join(d, 'o'), os.path.join(d, 'lie')
    subprocess.run(['as', '-o', objet, '-'], input=s, text=True, encoding='utf-8', check=True)
    subprocess.run(['ld', '-z', 'noseparate-code', *(f'--section-start=.{n}={a:#x}' for n, a in debut.items()),
                    '-o', lie, objet], check=True)
    for nom, attendu in (('text', code), ('rodata', rodata)):
        bin = os.path.join(d, nom)
        subprocess.run(['objcopy', '-O', 'binary', '-j', '.' + nom, lie, bin], check=True)
        with open(bin, 'rb') as f:
            assert f.read() == attendu, f".{nom} : octets différents de ceux de as\n{s}"


def lancer(exe):
    try:
        r = subprocess.run([exe], input=ENTREE.encode(), capture_output=True, timeout=5)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return None


def essai(graine):
    src = Alea(graine).programme()
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a'), os.path.join(d, 'b')
        subprocess.run(['cc', *bref.CFLAGS, '-w', '-x', 'c', '-', '-o', a], input=bref.transpiler(src), text=True, check=True)
        s = bref.assembler(src)
        memes_octets(s, d)
        bref.compiler_elf(s, b)
        code, octets = amorce.compiler(BREFC, src)
        assert code == 0, f"brefc refuse la graine {graine} : {octets[:200]}\n{src}"
        c = os.path.join(d, 'c')
        amorce.ecrire(c, octets)
        ra, rb, rc = lancer(a), lancer(b), lancer(c)
    return graine, src, ra, rb, rc


def comparer(nombre, graine=0):
    """Rend (complets, arrêtés sur erreur, trop longs) ; lève AssertionError au premier écart."""
    bilan = [0, 0, 0]
    preparer()
    with pool() as p:
        for g, src, ra, rb, rc in p.map(essai, range(graine, graine + nombre), chunksize=4):
            assert ra == rb == rc, f"écart, graine {g}\n{src}\nC   : {ra}\nelf : {rb}\nulc : {rc}"
            bilan[2 if ra is None else 1 if ra[2] else 0] += 1
    return bilan


if __name__ == '__main__':
    n, g = [int(x) for x in sys.argv[1:]] + [300, 0][len(sys.argv) - 1:]
    print("aucun écart : %d complets, %d arrêtés sur erreur, %d trop longs" % tuple(comparer(n, g)))

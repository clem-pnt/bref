#!/usr/bin/env python3
"""Compilateur v5 : langage à une lettre -> C99, assembleur ou code machine x86-64. Voir SPEC.md.

  bref.py c     prog.brf     affiche le C généré
  bref.py asm   prog.brf     affiche l'assembleur généré
  bref.py min   prog.brf     affiche la version compacte
  bref.py build prog.brf     compile vers ./prog   (compilateur : $CC, sinon cc)
  bref.py run   prog.brf     compile dans un dossier temporaire et exécute

Options de build et run :
  --asm          passe par l'assembleur (as + ld, Linux x86-64) au lieu du C
  --elf          écrit directement le code machine, sans aucun outil externe (Linux x86-64)
  --sans-verif   retire la vérification des indices de tableaux (vaut aussi pour asm)
"""
import os, re, sys
import gen_asm, gen_c, gen_elf          # subprocess et tempfile : chargés au besoin, --elf s'en passe
from gen_c import BIN, CFLAGS, UN

EXPR = set(BIN) | set(UN) | set('cgjkz')     # lettres qui commencent une expression
ATOMES = ('nombre', 'nom')
INT_MAX = 2**31 - 1
UMASK = os.umask(0)
os.umask(UMASK)                             # le seul moyen de la lire est de la changer
CASES_MAX = 2**28                           # total des tableaux : 1 Gio



class Erreur(Exception):
    pass


def echec(tok, msg):
    raise Erreur(f"{tok[2]}:{tok[3]}: {msg}")


def nom_tok(tok):
    return "fin de fichier" if tok[0] == 'fin' else f"'{tok[1]}'"


# ---------------------------------------------------------------- lexer
LEX = re.compile(r'(?P<blanc>[ \t\r\n]+|#[^\n]*)|(?P<nombre>[0-9]+)'
                 r'|(?P<texte>"(?:[^"\\\n]|\\.)*")|(?P<nom>[A-Z][A-Z0-9]*)|(?P<mot>[a-z])|(?P<virgule>,)')


def lexer(src):
    """Jetons (genre, texte, ligne, colonne). Les virgules sont validées puis retirées."""
    toks, virgule, pos, ligne, debut = [], None, 0, 1, 0
    while pos < len(src):
        m = LEX.match(src, pos)
        ici = ('?', src[pos], ligne, pos - debut + 1)
        if not m:
            echec(ici, "guillemet non fermé sur la ligne" if src[pos] == '"'
                  else f"caractère interdit {src[pos]!r}")
        genre, txt, pos = m.lastgroup, m.group(), m.end()
        if genre == 'blanc':
            if '\n' in txt:
                ligne += txt.count('\n')
                debut = m.start() + txt.rindex('\n') + 1
            continue
        tok = (txt if genre == 'mot' else genre, txt, ici[2], ici[3])
        avant = toks[-1][0] if toks else ''
        if genre == 'virgule':
            if virgule or avant not in ATOMES + ('k',):
                echec(tok, "virgule superflue : elle doit suivre un nombre, un nom ou k")
            virgule = tok
            continue
        if genre in ATOMES and avant in ATOMES and not virgule:
            echec(tok, f"virgule manquante entre '{toks[-1][1]}' et '{txt}'")
        if virgule and genre == 'mot' and txt not in EXPR:
            echec(virgule, f"virgule superflue devant '{txt}'")
        if genre == 'nombre' and (len(txt.lstrip('0')) > 10 or int(txt) > INT_MAX):
            echec(tok, f"entier trop grand (maximum {INT_MAX})")
        toks.append(tok)
        virgule = None
    if virgule:
        echec(virgule, "virgule superflue en fin de fichier")
    return toks + [('fin', '', ligne, pos - debut + 1)]


def compacter(toks):
    out = ''
    for avant, tok in zip([('', '')] + toks, toks):
        out += (',' if avant[0] in ATOMES and tok[0] in ATOMES else '') + tok[1]
    return out


# --------------------------------------------------------------- parseur
# Arbre produit, en tuples :
#   expressions   ('nombre', n) ('nom', X) ('g', X) ('k',) ('gk',) ('z', T, indice, ligne)
#                 ('zp', T, indice, ligne, adresse, taille) si T est un paramètre, ('jet', e)
#                 ('adr', T) : adresse d'un tableau passé en argument
#                 ('un', lettre, e) ('bin', lettre, e1, e2) ('c', F, [e...])
#   instructions  ('v', X, e) ('vg', X, e) ('vz', T, indice, ligne, e) ('r', e) ('p', e) ('pt', e) ('texte', octets)
#                 ('vzp', T, indice, ligne, adresse, taille, e) ('semer', e)
#                 ('q', e) ('c', F, [e...]) ('j',) ('i', cond, alors, sinon ou None) ('w', cond, corps)
# Un paramètre tableau zT devient deux paramètres entiers : @aT (adresse) et @nT (taille).
class Parseur:
    def __init__(self, src):
        self.toks, self.i = lexer(src), 0
        self.genres = {}                        # fonction -> genre de chaque paramètre : 'n' ou 'z'
        self.globales = {}                      # nom -> déjà déclarée ?
        self.recus, self.hasard = set(), False  # tableaux reçus en paramètre ; hasard : j ou h utilisé ?
        self.constantes = {}                    # nom -> valeur
        self.tableaux, self.lit = {}, False     # tableaux : nom -> taille ; lit : k utilisé ?
        self.locales, self.dans_init = {}, False
        self.fonctions, self.init = [], []      # (nom, params, locales, corps) ; (globale, e)
        self.passe1()
        self.passe2()

    def lire(self, genre=None, quoi=None):
        tok = self.toks[self.i]
        if genre and tok[0] != genre:
            echec(tok, f"{quoi or repr(genre)} attendu, {nom_tok(tok)} trouvé")
        self.i += 1
        return tok

    def vu(self):
        return self.toks[self.i][0]

    def entete(self):
        self.lire('f')
        nom, params, genres = self.lire('nom', "nom de fonction"), [], ''
        while self.vu() in ('nom', 'z'):
            tableau = self.vu() == 'z' and self.lire()
            p = self.lire('nom', "nom de tableau")
            ajout = ['@a' + p[1], '@n' + p[1]] if tableau else [p[1]]
            if ajout[0] in params:
                echec(p, f"paramètre '{p[1]}' en double")
            if not tableau:
                self.pas_constante(p)
            params += ajout
            genres += 'z' if tableau else 'n'
        self.lire('t')
        return nom, params, genres

    def pas_constante(self, nom):
        if nom[1] in self.constantes:
            echec(nom, f"'{nom[1]}' est une constante : choisis un autre nom de variable")

    def constante(self):
        """Évalue une expression faite de nombres et de constantes déjà définies."""
        tok = self.lire()
        g = tok[0]
        if g == 'nombre':
            return int(tok[1])
        if g == 'nom':
            if tok[1] not in self.constantes:
                echec(tok, f"constante '{tok[1]}' inconnue à cet endroit")
            return self.constantes[tok[1]]
        if g in UN:
            v = self.constante()
            return gen_asm.int32(-v) if g == 'u' else int(not v)
        if g not in BIN:
            echec(tok, f"valeur constante attendue, {nom_tok(tok)} trouvé")
        v = gen_asm.calculer(g, self.constante(), self.constante())
        if v is None:
            echec(tok, "division impossible dans une constante")
        return v

    # Passe 1 : signatures des fonctions et globales, tableaux et constantes
    def passe1(self):
        prof = 0
        while self.vu() != 'fin':
            g = self.vu()
            if g == 'f':
                nom, _, genres = self.entete()
                if nom[1] in self.genres:
                    echec(nom, f"fonction '{nom[1]}' déjà définie")
                self.genres[nom[1]] = genres
                prof += 1
                continue
            self.i += 1
            prof += (g in ('i', 'w')) - (g == 'e')
            if g == 'z' and prof == 0:
                nom, taille = self.lire('nom', "nom de tableau"), self.toks[self.i]
                n = self.constante()
                if nom[1] in self.tableaux:
                    echec(nom, f"tableau '{nom[1]}' déjà déclaré")
                self.tableaux[nom[1]] = n
                if n <= 0 or sum(self.tableaux.values()) > CASES_MAX:
                    echec(taille, f"taille invalide (1 à {CASES_MAX} cases, tous tableaux cumulés)")
            if g == 'k' and prof == 0:
                nom = self.lire('nom', "nom de constante")
                if nom[1] in self.constantes:
                    echec(nom, f"constante '{nom[1]}' déjà définie")
                self.constantes[nom[1]] = self.constante()
            if g == 'v' and prof == 0 and self.vu() == 'g':
                self.i += 1
                nom = self.lire('nom', "nom de globale")
                if nom[1] in self.globales:
                    echec(nom, f"globale '{nom[1]}' déjà déclarée")
                self.globales[nom[1]] = False
                while self.vu() in EXPR or self.vu() in ATOMES:     # saute la valeur initiale
                    self.i += 1
        if self.genres.get('MAIN') != '':
            echec(self.toks[-1], "il faut une fonction MAIN sans paramètre")
        self.i = 0

    def expr(self):
        tok = self.lire()
        g, txt = tok[0], tok[1]
        if g == 'nombre':
            return 'nombre', int(txt)
        if g == 'nom' and txt in self.constantes:
            return 'nombre', self.constantes[txt]
        if g == 'nom':
            if txt not in self.locales:
                echec(tok, f"variable locale '{txt}' lue avant toute affectation")
            return 'nom', txt
        if g == 'g' and self.vu() == 'k':
            self.lire()
            return ('gk',)
        if g == 'g':
            return 'g', self.globale()
        if g == 'k':
            self.lit = True
            return ('k',)
        if g == 'z':
            nom, indice, ligne, *zone = self.case()
            return 'zp' if zone else 'z', nom, indice, ligne, *zone
        if g == 'j':
            self.hasard = True
            return 'jet', self.expr()
        if g in UN:
            return 'un', g, self.expr()
        if g in BIN:
            return 'bin', g, self.expr(), self.expr()
        if g != 'c':
            echec(tok, f"expression attendue, {nom_tok(tok)} trouvé")
        nom = self.lire('nom', "nom de fonction")
        if nom[1] not in self.genres:
            echec(nom, f"fonction '{nom[1]}' inconnue")
        genres, args = self.genres[nom[1]], []
        for k, genre in enumerate(genres):
            if genre == 'z':
                self.lire('z', f"tableau (argument {k + 1} de '{nom[1]}')")
                t = self.tableau()
                args += [('nom', '@a' + t), ('nom', '@n' + t)] if t in self.recus else [('adr', t), ('nombre', self.tableaux[t])]
                continue
            if self.vu() not in ATOMES and self.vu() not in EXPR:
                echec(self.toks[self.i], f"'{nom[1]}' attend {len(genres)} argument(s), {k} trouvé(s)")
            args.append(self.expr())
        return 'c', nom[1], args

    def globale(self):
        nom = self.lire('nom', "nom de globale")
        if nom[1] not in self.globales:
            echec(nom, f"globale '{nom[1]}' non déclarée au niveau du fichier")
        if self.dans_init and not self.globales[nom[1]]:
            echec(nom, f"globale '{nom[1]}' lue avant son initialisation")
        return nom[1]

    def tableau(self):
        nom = self.lire('nom', "nom de tableau")
        if nom[1] not in self.tableaux and nom[1] not in self.recus:
            echec(nom, f"tableau '{nom[1]}' non déclaré")
        return nom[1]

    def case(self):
        t, ligne = self.tableau(), self.toks[self.i - 1][2]
        zone = [('nom', '@a' + t), ('nom', '@n' + t)] if t in self.recus else []
        return t, self.expr(), ligne, *zone

    def texte(self):
        tok = self.lire()

        def echappe(m):
            if m[1] not in 'n"\\':
                echec(tok, f"échappement '{m[0]}' inconnu (possibles : \\n \\\" \\\\)")
            return '\n' if m[1] == 'n' else m[1]
        return re.sub(r'\\(.)', echappe, tok[1][1:-1]).encode('utf-8')

    def si(self, boucle):
        """Ce qui suit la lettre i, ou o : « ou si » vaut un i placé seul dans le sinon."""
        cond = self.expr()
        self.lire('t')
        alors, fin = self.bloc('eyo', boucle)
        sinon = self.bloc('e', boucle)[0] if fin == 'y' else [self.si(boucle)] if fin == 'o' else None
        return 'i', cond, alors, sinon

    def bloc(self, fins='e', boucle=False):
        """Instructions jusqu'à une lettre de `fins` ; rend (instructions, lettre de fin)."""
        out, ouvre = [], self.toks[self.i - 1]
        while self.vu() not in tuple(fins):
            tok = self.lire()
            g = tok[0]
            if g == 'v' and self.vu() == 'z':
                self.lire()
                case = self.case()
                out.append(('vz' if len(case) == 3 else 'vzp', *case, self.expr()))
            elif g == 'v' and self.vu() == 'g':
                self.lire()
                out.append(('vg', self.globale(), self.expr()))
            elif g == 'v':
                nom = self.lire('nom', "nom de variable")
                self.pas_constante(nom)
                out.append(('v', nom[1], self.expr()))
                self.locales.setdefault(nom[1], 'locale')
            elif g == 'p' and self.vu() == 't':         # t ne commence jamais une expression
                self.lire()
                out.append(('pt', self.expr()))
            elif g == 'p' and self.vu() == 'texte':
                out.append(('texte', self.texte()))
            elif g in ('r', 'p', 'q'):
                out.append((g, self.expr()))
            elif g == 'h':
                self.hasard = True
                out.append(('semer', self.expr()))
            elif g == 'j':
                if not boucle:
                    echec(tok, "'j' en dehors d'une boucle 'w'")
                out.append(('j',))
            elif g == 'c':
                self.i -= 1
                out.append(self.expr())
            elif g == 'i':
                out.append(self.si(boucle))
                continue                                # pas de 't' après 'e'
            elif g == 'w':
                cond = self.expr()
                self.lire('t')
                out.append(('w', cond, self.bloc('e', True)[0]))
                continue
            elif g == 'fin':
                echec(tok, f"'e' manquant pour le bloc ouvert en {ouvre[2]}:{ouvre[3]}")
            else:
                echec(tok, f"instruction attendue, {nom_tok(tok)} trouvé")
            self.lire('t')
        return out, self.lire()[0]

    # Passe 2 : corps des fonctions et initialisation des globales
    def passe2(self):
        while self.vu() != 'fin':
            if self.vu() == 'f':
                nom, params, _ = self.entete()
                self.locales = dict.fromkeys(params, 'param')
                self.recus = {p[2:] for p in params if p[:2] == '@a'}
                corps, _ = self.bloc()
                locales = [v for v, sorte in self.locales.items() if sorte == 'locale']
                self.fonctions.append((nom[1], params, locales, corps))
            elif self.vu() == 'z':
                self.i += 2                             # déjà traité en passe 1
                self.constante()
                self.lire('t')
            elif self.vu() == 'k':                      # déjà traité en passe 1
                self.i += 2
                self.constante()
                self.lire('t')
            else:
                self.lire('v', "définition 'f', globale 'vg', tableau 'z' ou constante 'k'")
                self.lire('g', "'g' (au niveau du fichier, une variable est globale)")
                nom = self.lire('nom', "nom de globale")[1]
                self.locales, self.recus, self.dans_init = {}, set(), True
                self.init.append((nom, self.expr()))
                self.lire('t')
                self.globales[nom], self.dans_init = True, False


def transpiler(src):
    return gen_c.generer(Parseur(src))


def assembler(src, verif=True):
    return gen_asm.generer(Parseur(src), verif)


def outil(cmd, entree):
    import subprocess
    code = subprocess.run(cmd, input=entree, text=True, encoding='utf-8').returncode
    if code:
        sys.exit(f"échec de {cmd[0]} (code {code})")


def compiler_c(c, sortie, verif=True):
    outil([os.environ.get('CC', 'cc'), *CFLAGS, *([] if verif else ['-DSANS_VERIF']),
           '-x', 'c', '-', '-o', sortie], c)


def compiler_elf(s, sortie):
    octets = gen_elf.generer(s)
    if os.path.isfile(sortie):
        os.unlink(sortie)                               # peut être en cours d'exécution
    with open(sortie, 'wb') as f:
        f.write(octets)
    os.chmod(sortie, 0o777 & ~UMASK)


def compiler_asm(s, sortie):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        objet = os.path.join(d, 'prog.o')
        outil(['as', '-o', objet, '-'], s)
        outil(['ld', '-s', '-z', 'noseparate-code', '-o', sortie, objet], '')


def main():
    sys.setrecursionlimit(20000)                        # longues suites de « ou si »
    options = {a for a in sys.argv[1:] if a.startswith('--')}
    args = [a for a in sys.argv[1:] if a not in options]
    if (len(args) != 2 or args[0] not in ('c', 'asm', 'min', 'build', 'run')
            or options - {'--asm', '--elf', '--sans-verif'} or options >= {'--asm', '--elf'}):
        sys.exit(__doc__)
    (mode, chemin), verif = args, '--sans-verif' not in options
    if (mode in ('build', 'run') and options & {'--asm', '--elf'}
            and (sys.platform != 'linux' or os.uname().machine != 'x86_64')):
        sys.exit("--asm et --elf ne produisent que du Linux x86-64 : sans eux, on passe par le C")
    try:
        with open(chemin, encoding='utf-8') as f:
            src = f.read()

        def compiler(sortie):
            if '--elf' in options:
                compiler_elf(assembler(src, verif), sortie)
            elif '--asm' in options:
                compiler_asm(assembler(src, verif), sortie)
            else:
                compiler_c(transpiler(src), sortie, verif)

        if mode == 'c':
            print(transpiler(src), end='')
        elif mode == 'asm':
            print(assembler(src, verif), end='')
        elif mode == 'min':
            Parseur(src)
            print(compacter(lexer(src)))
        elif mode == 'build':
            sortie = os.path.splitext(os.path.basename(chemin))[0]
            if os.path.exists(sortie) and os.path.samefile(sortie, chemin):
                sys.exit("la sortie écraserait la source : donne-lui une extension .brf")
            compiler(sortie)
        else:
            import subprocess, tempfile
            with tempfile.TemporaryDirectory() as d:
                exe = os.path.join(d, 'prog')
                compiler(exe)
                code = subprocess.run([exe]).returncode
            sys.exit(code if code >= 0 else 128 - code)
    except Erreur as e:
        sys.exit(f"{chemin}:{e}")
    except UnicodeDecodeError:
        sys.exit(f"{chemin}: le fichier n'est pas en UTF-8")
    except OSError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()

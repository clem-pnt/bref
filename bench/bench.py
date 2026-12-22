#!/usr/bin/env python3
"""Compare Bref au C écrit à la main et à Python : python3 bench/bench.py

Temps médian du programme entier, lancement compris. Les programmes font le même calcul
avec le même algorithme, et on vérifie qu'ils affichent la même chose.
"""
import os, re, subprocess, sys, tempfile, time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import amorce, bref

PROGRAMMES = ['fib', 'crible', 'tri', 'matrices', 'collatz']
COLONNES = ['C', 'Bref', '--elf', 'brefc', 'Python']


def lire(nom):
    with open(os.path.join(ICI, nom), encoding='utf-8') as f:
        return f.read()


def median(action, fois):
    temps = []
    for _ in range(fois):
        debut = time.perf_counter()
        resultat = action()
        temps.append(time.perf_counter() - debut)
    return sorted(temps)[fois // 2] * 1000, resultat


def ligne(nom, valeurs, unite=''):
    print(f"{nom:<12}" + ''.join(f"{v:>10}" for v in valeurs) + unite)


def tasser(c):
    """Retire les espaces inutiles d'un source C."""
    return '\n'.join(x if x[0] == '#' else re.sub(r'\s*(\W)\s*', r'\1', x)
                     for x in re.split(r'\n(?=#)|(?<=>)\n|(?<=\d)\n(?=static)', re.sub(r'\n\s+', ' ', c).strip()))


def main():
    with tempfile.TemporaryDirectory() as d:
        brefc = os.path.join(d, 'brefc')
        amorce.amorcer(brefc)
        exe = lambda nom, col: os.path.join(d, nom + col)
        cc = os.environ.get('CC', 'cc')
        compiler = {
            'C': lambda n: subprocess.run([cc, '-O2', '-o', exe(n, 'C'), os.path.join(ICI, n + '.c')], check=True),
            'Bref': lambda n: bref.compiler_c(bref.transpiler(lire(n + '.brf')), exe(n, 'Bref')),
            '--elf': lambda n: bref.compiler_elf(bref.assembler(lire(n + '.brf')), exe(n, '--elf')),
            'brefc': lambda n: amorce.ecrire(exe(n, 'brefc'), amorce.compiler(brefc, lire(n + '.brf'))[1]),
        }
        compilation = {col: sum(median(lambda: f(n), 5)[0] for n in PROGRAMMES) for col, f in compiler.items()}
        ligne('temps (ms)', COLONNES)
        for n in PROGRAMMES:
            temps, sorties = [], set()
            for col in COLONNES:
                cmd = [sys.executable, os.path.join(ICI, n + '.py')] if col == 'Python' else [exe(n, col)]
                t, sortie = median(lambda: subprocess.run(cmd, capture_output=True, check=True).stdout,
                                   3 if col == 'Python' else 15)
                temps.append(f"{t:.0f}" if t >= 10 else f"{t:.1f}")
                sorties.add(sortie)
            assert len(sorties) == 1, f"{n} : résultats différents"
            ligne(n, temps)
        print()
        ligne('', COLONNES[:4])
        ligne('compiler', [f"{compilation[c] / len(PROGRAMMES):.1f}" for c in COLONNES[:4]], '   ms par programme')
        ligne('exécutable', [round(sum(os.path.getsize(exe(n, c)) for n in PROGRAMMES) / len(PROGRAMMES))
                             for c in COLONNES[:4]], '   octets en moyenne')
        print()
        ligne('source', ['C', 'Bref'], '   caractères, sans espaces ni commentaires')
        for n in PROGRAMMES:
            ligne(n, [len(tasser(lire(n + '.c'))), len(bref.compacter(bref.lexer(lire(n + '.brf'))))])


if __name__ == '__main__':
    main()

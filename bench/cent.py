#!/usr/bin/env python3
"""Une centaine de programmes écrits en Bref et en C, rangés par famille dans bench/cent.

    python3 bench/cent.py               mesure complète, environ quatre minutes
    python3 bench/cent.py --verifier    compare seulement les résultats (une dizaine de secondes)
    python3 bench/cent.py --rapide      une seule série, pour essayer
    python3 bench/cent.py --quand-meme  mesure même si la machine est occupée
    python3 bench/cent.py --brefc       remesure seulement brefc, avec le C pour référence (deux minutes)

Bref n'a pas d'objets : dans « objets » et « structures », le C utilise des struct et Bref un
tableau par champ. Même méthode de mesure que bench.py.
"""
import json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from bench import ICI, OCCUPATION_MAX, activite, amorce, bref, jumeaux, occupation, resume

DOSSIER = os.path.join(ICI, 'cent')
VERSIONS = ['C', 'Bref', 'Bref --elf', 'brefc']
SERIES = 15


def lire(chemin):
    with open(chemin, encoding='utf-8') as f:
        return f.read()


def compiler(nom, exe, brefc):
    base = os.path.join(DOSSIER, nom)
    src = lire(base + '.brf')
    subprocess.run([os.environ.get('CC', 'cc'), '-O2', '-o', exe(nom, 'C'), base + '.c'], check=True)
    bref.compiler_c(bref.transpiler(src), exe(nom, 'Bref'))
    bref.compiler_elf(bref.assembler(src), exe(nom, 'Bref --elf'))
    code, octets = amorce.compiler(brefc, src)
    assert code == 0, f"brefc refuse {nom} : {octets[:200]}"
    amorce.ecrire(exe(nom, 'brefc'), octets)


def verifier(nom, exe):
    resultats = [subprocess.run([exe(nom, v)], stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
                 for v in VERSIONS]
    assert all((r.returncode, r.stdout, r.stderr) == (0, resultats[0].stdout, b'') for r in resultats), \
        f"{nom} : résultats différents\n" + '\n'.join(f"{v} : {r.returncode} {r.stdout[:100]} {r.stderr[:200]}"
                                                     for v, r in zip(VERSIONS, resultats))


def main():
    options = set(sys.argv[1:])
    if options - {'--verifier', '--rapide', '--quand-meme', '--brefc'}:
        sys.exit(__doc__)
    noms = sorted(os.path.join(f, p[:-4]) for f in os.listdir(DOSSIER)
                  for p in os.listdir(os.path.join(DOSSIER, f)) if p.endswith('.brf'))
    with tempfile.TemporaryDirectory() as d:
        exe = lambda nom, v: os.path.join(d, f"{nom} {v}".replace('/', '_').replace(' ', '_'))
        brefc = os.path.join(d, 'brefc')
        amorce.amorcer(brefc)
        with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 3)) as p:
            list(p.map(lambda n: compiler(n, exe, brefc), noms))
            list(p.map(lambda n: verifier(n, exe), noms))
        print(f"{len(noms)} programmes : mêmes résultats en C, Bref, Bref --elf et brefc")
        if '--verifier' in options:
            return

        avant = activite()
        time.sleep(3)
        apres = activite()
        repos = occupation(avant, apres)
        if repos > OCCUPATION_MAX and '--quand-meme' not in options:
            sys.exit(f"La machine est occupée à {repos:.0f} % : ferme ce qui tourne, ou ajoute --quand-meme.")
        coeur = min(os.sched_getaffinity(0), key=lambda n: (sum(apres[j][0] - avant[j][0] for j in jumeaux(n)), -n))
        os.sched_setaffinity(0, {coeur})
        seul = '--brefc' in options
        temps = {(n, v): [] for n in noms for v in (('C', 'brefc') if seul else VERSIONS)}
        series = 1 if '--rapide' in options else SERIES
        for serie in range(series):
            print(f'\rsérie {serie + 1}/{series}', end='', file=sys.stderr, flush=True)
            paires = list(temps)
            random.shuffle(paires)
            for p in paires:
                debut = time.perf_counter()
                subprocess.run([exe(*p)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
                temps[p].append((time.perf_counter() - debut) * 1000)
        print('\r' + ' ' * 20 + '\r', end='', file=sys.stderr)

    if seul:                                                # le reste vient de la dernière mesure complète
        with open(os.path.join(ICI, 'cent.json'), encoding='utf-8') as f:
            mesures = json.load(f)['mesures']
        for n in noms:
            mesures[n]['brefc'] = resume([b / c * mesures[n]['C']['ms'] for b, c in zip(temps[n, 'brefc'], temps[n, 'C'])])
    else:
        mesures = {n: {v: resume(temps[n, v]) for v in VERSIONS} for n in noms}
    fois = {n: {v: mesures[n][v]['ms'] / mesures[n]['C']['ms'] for v in VERSIONS} for n in noms}
    moyenne = lambda liste, v: statistics.geometric_mean(fois[n][v] for n in liste)
    familles = {}
    for n in noms:
        familles.setdefault(n.split('/')[0], []).append(n)
    print('\n| fois le temps du C | programmes | ' + ' | '.join(VERSIONS[1:]) + ' |\n|---|' + '--:|' * len(VERSIONS))
    for nom, liste in [*familles.items(), ('**ensemble**', noms)]:
        print(f"| {nom} | {len(liste)} | " + ' | '.join(f"{moyenne(liste, v):.2f}".replace('.', ',') for v in VERSIONS[1:]) + ' |')
    print()
    for v in VERSIONS[1:]:
        ordre = sorted(noms, key=lambda n: fois[n][v])
        print(f"{v} : médiane {statistics.median(fois[n][v] for n in noms):.2f}, meilleur {fois[ordre[0]][v]:.2f} ({ordre[0]}), "
              f"pires " + ', '.join(f"{fois[n][v]:.2f} ({n})" for n in ordre[:-6:-1]))
    if '--rapide' not in options:
        with open(os.path.join(ICI, 'cent.json'), 'w', encoding='utf-8') as f:
            json.dump(dict(date=time.strftime('%Y-%m-%d'), occupation_avant=round(repos, 1), mesures=mesures,
                           familles={k: {v: moyenne(l, v) for v in VERSIONS} for k, l in familles.items()},
                           ensemble={v: moyenne(noms, v) for v in VERSIONS}), f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

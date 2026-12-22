#!/usr/bin/env python3
"""Compare Bref à d'autres langages.

    python3 bench/bench.py               mesure complète, une dizaine de minutes
    python3 bench/bench.py --rapide      une seule série, pour essayer
    python3 bench/bench.py --quand-meme  mesure même si la machine est occupée
    python3 bench/bench.py --brefc       remesure seulement brefc, avec le C pour référence (une minute)

Tous les programmes tournent sur un seul cœur, série après série, dans un ordre tiré au
hasard à chaque série. On garde la médiane, et ± donne la moitié de l'écart entre le premier
et le troisième quartile. Le temps compte le lancement. Les sorties sont comparées.
Avec --brefc, les autres chiffres restent ceux de la dernière mesure complète, et le temps de brefc
est son rapport au C, pris série par série, appliqué au temps du C de cette mesure.
Il faut gcc ; Rust et Node sont mesurés s'ils sont installés.
"""
import json, os, platform, random, shutil, statistics, subprocess, sys, tempfile, time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
import amorce, bref

REGLAGE = ['fib', 'crible', 'tri', 'matrices', 'collatz']        # ont servi à régler les optimisations
NEUFS = ['reines', 'mandelbrot', 'hachage', 'distance']         # ajoutés ensuite ; le compilateur a été revu depuis
PROGRAMMES = REGLAGE + NEUFS
SERIES, SERIES_PYTHON, SERIES_COMPILATION = 15, 3, 15     # Python est trop lent pour 15 séries
OCCUPATION_MAX = 5                                        # % du processeur, avant de commencer


def activite():
    """Temps occupé et temps total de chaque processeur logique."""
    with open('/proc/stat') as f:
        lignes = [l.split() for l in f if l.startswith('cpu') and l[3] != ' ']
    r = {}
    for l in lignes:
        t = [int(x) for x in l[1:9]]
        r[int(l[0][3:])] = (sum(t) - t[3] - t[4], sum(t))
    return r


def occupation(avant, apres, sauf=()):
    p = [n for n in avant if n not in sauf]
    total = sum(apres[n][1] - avant[n][1] for n in p)
    return 100 * sum(apres[n][0] - avant[n][0] for n in p) / max(total, 1)


def jumeaux(n):
    with open(f'/sys/devices/system/cpu/cpu{n}/topology/thread_siblings_list') as f:
        r = set()
        for x in f.read().strip().split(','):
            a, _, b = x.partition('-')
            r |= set(range(int(a), int(b or a) + 1))
        return r


def chrono(cmd, entree=None, sortie=subprocess.PIPE, dossier=None):
    debut = time.perf_counter()
    p = subprocess.run(cmd, stdin=entree or subprocess.DEVNULL, stdout=sortie, stderr=subprocess.PIPE,
                       cwd=dossier)
    duree = (time.perf_counter() - debut) * 1000
    if p.returncode:
        sys.exit(f"échec de {' '.join(cmd)}\n{p.stderr.decode()}")
    return duree, p.stdout


def resume(temps):
    if len(temps) < 2:
        return dict(ms=temps[0], ecart=None, essais=1)
    q = statistics.quantiles(temps, n=4, method='inclusive')
    return dict(ms=q[1], ecart=(q[2] - q[0]) / 2, essais=len(temps))


def nombre(x):
    return (f'{x:.0f}' if x >= 100 else f'{x:.1f}').replace('.', ',')


def tableau(titre, colonnes, lignes):
    print(f"\n| {titre} | " + ' | '.join(colonnes) + ' |\n|---|' + '--:|' * len(colonnes))
    for nom, valeurs in lignes:
        print(f'| {nom} | ' + ' | '.join(
            nombre(v['ms']) + (f" ± {nombre(v['ecart'])}" if v['ecart'] is not None else '')
            for v in valeurs) + ' |')


def version(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.split('\n')[0]


def main():
    options = set(sys.argv[1:])
    if options - {'--rapide', '--quand-meme', '--brefc'} or platform.system() != 'Linux':
        sys.exit(__doc__)
    rapide, seul = '--rapide' in options, '--brefc' in options

    avant = activite()
    time.sleep(3)
    apres = activite()
    repos = occupation(avant, apres)
    if repos > OCCUPATION_MAX and '--quand-meme' not in options:
        sys.exit(f"La machine est occupée à {repos:.0f} % : ferme ce qui tourne, ou ajoute --quand-meme.")
    # le cœur physique le plus calme
    coeur = min(os.sched_getaffinity(0),
                key=lambda n: (sum(apres[j][0] - avant[j][0] for j in jumeaux(n)), -n))
    os.sched_setaffinity(0, {coeur})

    with tempfile.TemporaryDirectory() as d:
        brefc = os.path.join(d, 'brefc')
        amorce.amorcer(brefc)
        source = lambda n, ext: os.path.join(ICI, f'{n}.{ext}')
        exe = lambda n, v: os.path.join(d, 'exe', v.replace(' ', '_'), n)
        cc = os.environ.get('CC', 'cc')
        build = [sys.executable, os.path.join(RACINE, 'bref.py'), 'build']
        # la commande que l'on tape pour compiler, lancement de Python compris
        compiler = {'C': lambda n, s: [cc, '-O2', '-o', s, source(n, 'c')]}
        if shutil.which('rustc'):
            compiler['Rust'] = lambda n, s: ['rustc', '-O', '-o', s, source(n, 'rs')]
        compiler['Bref'] = lambda n, s: build + [source(n, 'brf')]
        compiler['Bref --sans-verif'] = lambda n, s: build + ['--sans-verif', source(n, 'brf')]
        compiler['Bref --elf'] = lambda n, s: build + ['--elf', source(n, 'brf')]
        compiler['brefc'] = lambda n, s: [brefc]

        if seul:
            compiler = {v: compiler[v] for v in ('C', 'brefc')}

        def compilation(v, n):
            s = exe(n, v)
            os.makedirs(os.path.dirname(s), exist_ok=True)
            if v != 'brefc':
                return chrono(compiler[v](n, s), dossier=os.path.dirname(s))[0]
            with open(source(n, 'brf'), 'rb') as f, open(s, 'wb') as g:
                t = chrono([brefc], f, g)[0]
            os.chmod(s, 0o755)
            return t

        lancer = {v: (lambda n, v=v: [exe(n, v)]) for v in compiler}
        if shutil.which('node') and not seul:
            lancer['Node'] = lambda n: ['node', source(n, 'js')]
        if not seul:
            lancer['Python'] = lambda n: [sys.executable, source(n, 'py')]

        paires = [(v, n) for v in compiler for n in PROGRAMMES]
        for v, n in paires:
            compilation(v, n)
        temps = {p: [] for p in paires}
        for _ in range(1 if rapide else SERIES_COMPILATION):
            random.shuffle(paires)
            for p in paires:
                temps[p].append(compilation(*p))
        compil = {v: resume([statistics.mean(x) for x in zip(*(temps[v, n] for n in PROGRAMMES))])
                  for v in compiler}
        tailles = {v: round(statistics.mean(os.path.getsize(exe(n, v)) for n in PROGRAMMES)) for v in compiler}

        temps = {(v, n): [] for v in lancer for n in PROGRAMMES}
        sorties = {n: set() for n in PROGRAMMES}
        debut = activite()
        series = 1 if rapide else SERIES
        for serie in range(series):
            print(f'\rsérie {serie + 1}/{series}', end='', file=sys.stderr, flush=True)
            paires = [p for p in temps if p[0] != 'Python' or serie < SERIES_PYTHON]
            random.shuffle(paires)
            for v, n in paires:
                t, s = chrono(lancer[v](n))
                temps[v, n].append(t)
                sorties[n].add(s)
        print('\r' + ' ' * 20 + '\r', end='', file=sys.stderr)
        autour = occupation(debut, activite(), jumeaux(coeur))
        for n in PROGRAMMES:
            if len(sorties[n]) != 1:
                sys.exit(f'{n} : les langages ne donnent pas le même résultat')

    execution = {v: {n: resume(temps[v, n]) for n in PROGRAMMES} for v in lancer}
    if seul:                                                # le reste vient de la dernière mesure complète
        with open(os.path.join(ICI, 'resultats.json'), encoding='utf-8') as f:
            ancien = json.load(f)
        execution = {**ancien['execution'], 'brefc': {
            n: resume([b / c * ancien['execution']['C'][n]['ms'] for b, c in zip(temps['brefc', n], temps['C', n])])
            for n in PROGRAMMES}}
        lancer = execution
        compil = {**ancien['compilation'], 'brefc': compil['brefc']}
        tailles = {**ancien['octets'], 'brefc': tailles['brefc']}
        compiler = compil
    rapport, reglage, neufs = ({v: statistics.geometric_mean(execution[v][n]['ms'] / execution['C'][n]['ms'] for n in liste)
                                for v in lancer} for liste in (PROGRAMMES, REGLAGE, NEUFS))
    with open('/proc/cpuinfo') as f:
        cpu = next((l.split(':')[1].strip() for l in f if l.startswith('model name')), '?')
    versions = [version([cc, '--version']), 'Python ' + platform.python_version()]
    versions += [version(['rustc', '--version'])] if 'Rust' in lancer else []
    versions += ['Node ' + version(['node', '--version'])] if 'Node' in lancer else []

    if seul:
        cpu, versions = ancien['cpu'], ancien['versions']
    print(f"{cpu}, cœur {coeur}\n{', '.join(versions)}")
    print(f'occupation avant : {repos:.0f} %, des autres cœurs pendant : {autour:.0f} %')
    tableau('Exécution (ms)', list(lancer), [(n, [execution[v][n] for v in lancer]) for n in PROGRAMMES])
    for nom, valeurs in (('réglage', reglage), ('neufs', neufs), ('tous', rapport)):
        print(f'| **fois le C, {nom}** | ' + ' | '.join(f'{valeurs[v]:.2f}'.replace('.', ',') for v in lancer) + ' |')
    tableau('Compilation', list(compiler), [('temps (ms)', [compil[v] for v in compiler])])
    print('| exécutable (octets) | ' + ' | '.join(str(tailles[v]) for v in compiler) + ' |')
    if seul:
        repos, autour = ancien['occupation_avant'], ancien['occupation_autour']
    if not rapide:
        with open(os.path.join(ICI, 'resultats.json'), 'w', encoding='utf-8') as f:
            json.dump(dict(date=time.strftime('%Y-%m-%d'), cpu=cpu, versions=versions,
                           occupation_avant=round(repos, 1), occupation_autour=round(autour, 1),
                           rapport_au_c=rapport, rapport_reglage=reglage, rapport_neufs=neufs, execution=execution, compilation=compil, octets=tailles),
                      f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

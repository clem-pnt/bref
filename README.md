<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/titre-sombre.svg">
    <img src="docs/titre-clair.svg" alt="Bref" width="880">
  </picture>
</h1>

<p align="center">
  Un langage de programmation où chaque commande tient en une lettre.<br>
  La ligne au-dessus est un programme complet : il affiche 3628800, la factorielle de 10.
</p>

<p align="center">
  <a href="#essayer">Essayer</a> ·
  <a href="#les-lettres">Les lettres</a> ·
  <a href="#vitesse">Vitesse</a> ·
  <a href="SPEC.md">Le langage au complet</a>
</p>

## Le même, pour le relire

Les espaces ne comptent pas. On écrit serré ou aéré, c'est le même programme.

<table>
<tr><th align="left">Bref</th><th align="left">C</th></tr>
<tr><td valign="top">

```
f FACT, N t
  i l N, 2 t
    r 1 t
  e
  r m N, c FACT, s N, 1 t
e

f MAIN t
  p c FACT, 10 t
e
```

</td><td valign="top">

```c
int fact(int n) {
    if (n < 2) {
        return 1;
    }
    return n * fact(n - 1);
}

int main(void) {
    printf("%d\n", fact(10));
}
```

</td></tr>
</table>

Les minuscules sont les commandes, les majuscules les noms. L'opérateur passe devant : `m N, 3`
veut dire N × 3, donc ni parenthèses ni priorités à retenir. Il n'y a qu'un type, l'entier
32 bits.

## Essayer

Il faut Python 3 et gcc (ou clang).

```sh
git clone https://github.com/clem-pnt/bref && cd bref
python3 bref.py run exemples/devine.brf      # compile et lance
python3 bref.py build exemples/devine.brf    # crée ./devine
python3 bref.py min exemples/devine.brf      # montre la version compacte
```

Sous Linux x86-64, `--elf` écrit l'exécutable directement, sans gcc ni rien d'autre :

```sh
python3 bref.py run --elf exemples/melange.brf
```

## Les lettres

| Lettre | Sens | Lettre | Sens | Lettre | Sens |
|:-:|---|:-:|---|:-:|---|
| `f` | fonction | `i` | si | `a` | + |
| `v` | variable | `y` | sinon | `s` | − |
| `g` | variable globale | `w` | tant que | `m` | × |
| `z` | tableau | `j` | sortir de la boucle | `d` | ÷ |
| `c` | appeler | `t` | fin d'instruction | `h` | reste |
| `r` | renvoyer | `e` | fin de bloc | `u` | − devant un nombre |
| `p` | afficher | `b` | et | `l` | < |
| `k` | lire un nombre | `o` | ou | `q` | = |
| | | `n` | non | `x` | ≠ |

Il n'y a que 26 lettres, alors certaines servent deux fois selon l'endroit : `j6` tire un
nombre au hasard de 0 à 5, `o` en début d'instruction fait un « ou si », `q` quitte le
programme et `k` déclare une constante. Tout est dans [SPEC.md](SPEC.md).

## Vitesse

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/vitesse-sombre.svg">
  <img src="docs/vitesse-clair.svg" alt="Temps par rapport au C, en moyenne sur neuf programmes : Bref, C et Rust à égalité, Bref sans gcc 1,3 fois, Bref compilé par brefc 1,8 fois, JavaScript 2,8 fois." width="880">
</picture>

Temps par rapport au C, en moyenne sur neuf programmes. Plus la barre est courte, plus c'est
rapide. Python n'y est pas, sa barre serait vingt fois plus longue que celle de JavaScript.

Bref passe par gcc, donc il va à la même vitesse que le C. « Sans gcc », c'est l'option `--elf`.

<details>
<summary>Les neuf programmes en détail</summary>

<br>

Temps médian en millisecondes, lancement compris, sur un Ryzen 5 4600G : gcc 13.3 (`-O2`),
rustc 1.99, Node 20, Python 3.12. Les indices de tableaux sont vérifiés en Bref, pas en C.
La colonne `brefc` a été remesurée plus tard, en alternance avec le C, et ramenée à son temps.

| | C | Rust | Bref | Bref `--elf` | `brefc` | Node | Python |
|---|--:|--:|--:|--:|--:|--:|--:|
| fib | 295 | 507 | 260 | 377 | 493 | 1535 | 21602 |
| crible | 133 | 134 | 133 | 134 | 137 | 170 | 828 |
| tri | 170 | 116 | 146 | 120 | 426 | 354 | 22587 |
| matrices | 52,3 | 110 | 59,7 | 164 | 245 | 435 | 20922 |
| collatz | 157 | 83,7 | 154 | 178 | 220 | 287 | 7529 |
| reines | 40,6 | 38,7 | 37,7 | 42,7 | 40,9 | 75,6 | 482 |
| mandelbrot | 32,6 | 34,7 | 35,0 | 39,2 | 52,8 | 96,0 | 5140 |
| hachage | 54,0 | 45,0 | 55,1 | 59,5 | 59,8 | 103 | 688 |
| distance | 61,4 | 74,8 | 61,9 | 155 | 201 | 300 | 12711 |

Compiler un programme, démarrage de Python compris pour Bref :

| | C | Rust | Bref | Bref `--elf` | `brefc` |
|---|--:|--:|--:|--:|--:|
| temps (ms) | 43,1 | 93,6 | 75,4 | 27,1 | 0,6 |
| exécutable (octets) | 16026 | 4537676 | 16106 | 1547 | 1956 |

Taille du source en caractères, sans espaces ni commentaires :

| | C | Bref |
|---|--:|--:|
| fib | 108 | 53 |
| crible | 171 | 118 |
| tri | 238 | 172 |
| matrices | 278 | 223 |
| collatz | 177 | 136 |
| reines | 270 | 211 |
| mandelbrot | 285 | 223 |
| hachage | 279 | 225 |
| distance | 446 | 357 |

</details>

<details>
<summary>93 autres programmes, comparés au C</summary>

<br>

Ils sont rangés par famille dans [`bench/cent`](bench/cent), avec chacun sa version C. Les
chiffres disent combien de fois le temps du C il faut, en moyenne.

| | programmes | Bref | Bref `--elf` | `brefc` |
|---|--:|--:|--:|--:|
| tris | 9 | 1,02 | 0,90 | 1,03 |
| texte | 9 | 1,01 | 1,11 | 1,27 |
| listes, arbres, files… | 10 | 1,00 | 1,18 | 1,29 |
| graphes | 8 | 1,03 | 1,19 | 1,32 |
| nombres | 10 | 0,98 | 1,22 | 1,31 |
| simulation | 9 | 1,07 | 1,33 | 1,54 |
| tableaux | 11 | 1,05 | 1,29 | 1,66 |
| programmation dynamique | 8 | 1,08 | 1,33 | 1,63 |
| récursion | 10 | 1,14 | 1,40 | 2,28 |
| objets | 9 | 1,08 | 1,23 | 1,63 |
| **ensemble** | **93** | **1,05** | **1,21** | **1,47** |

Là où ça se passe mal :

- Sur les particules, `--elf` met 2,9 fois le temps du C et `brefc` 5,4 fois. `brefc` met aussi
  4,4 fois le temps du C sur les partitions, un programme très récursif.
- Bref avec gcc met 2,2 fois le temps du C sur les particules et les sous-ensembles. Pour les
  sous-ensembles, c'est la vérification des indices ; `--sans-verif` l'enlève.
- Bref n'a pas d'objets. Dans cette famille, le C a des `struct` et Bref un tableau par champ.

Une partie de ces programmes a servi à améliorer le compilateur, ils ne sont donc pas tout à fait
neutres. Ce tableau-ci a été mesuré avec un jeu ouvert à côté ; les temps du C sont
stables à 1 % près d'une mesure à l'autre.

</details>

Pour refaire les mesures, machine au repos : `python3 bench/bench.py` (une dizaine de minutes) et
`python3 bench/cent.py` (quatre minutes). Avec `--brefc`, seul `brefc` est remesuré, en trois
minutes pour les deux.

## Bref écrit en Bref

[`brefc.brf`](brefc.brf) est un compilateur Bref écrit en Bref. Il lit un programme et sort un
exécutable Linux.

```sh
python3 amorce.py
./brefc < exemples/melange.brf > melange
chmod +x melange && ./melange
```

`amorce.py` le compile une première fois avec `bref.py`, lui fait compiler son propre source,
recommence, et vérifie que les deux derniers résultats sont identiques. Les fonctions de base
(afficher, lire, tirer au hasard) sont du code machine recopié depuis `gen_asm.py`. Il optimise
moins que `bref.py`, donc ses programmes sont plus lents.

## Limites

- Pas de nombres à virgule, d'objets ni de fichiers, et du texte seulement pour l'afficher.
- Les tableaux ont une taille fixe, choisie à la compilation.
- `--asm`, `--elf` et `brefc` ne visent que Linux x86-64. Ailleurs, il faut passer par le C.
- clang devrait marcher, mais je n'ai testé qu'avec gcc.

## Tests

```sh
python3 test.py
python3 bench/cent.py --verifier    # compare les 93 programmes à leur version C
python3 fuzz.py 300                 # invente des programmes et compare toutes les façons de les compiler
```

Sous Linux x86-64, il leur faut aussi `as`, `ld` et `objcopy`.

## Licence

[MIT](LICENSE)

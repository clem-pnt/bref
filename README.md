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
  <img src="docs/vitesse-clair.svg" alt="Temps de cinq programmes en Bref, en C et en Python : Bref et C sont presque confondus, Python est loin derrière." width="880">
</picture>

Cinq petits programmes écrits de la même façon dans les trois langages. Bref passe par gcc,
donc il suit le C de très près. Attention, l'échelle est logarithmique : chaque trait vaut dix
fois le précédent. Sur `collatz`, Bref et C sont à égalité et leurs points se superposent.

<details>
<summary>Les chiffres, et ce que ça donne sans gcc</summary>

<br>

Temps médian en millisecondes, lancement compris, sur un Ryzen 5 4600G avec gcc 13.3 (`-O2`) et
Python 3.12. Les indices de tableaux sont vérifiés en Bref, pas en C.

| | C | Bref | Bref `--elf` | `brefc` | Python |
|---|--:|--:|--:|--:|--:|
| fib | 24 | 28 | 66 | 111 | 1994 |
| crible | 186 | 173 | 185 | 206 | 978 |
| tri | 9,9 | 8,6 | 16 | 37 | 1116 |
| matrices | 3,1 | 3,5 | 9,4 | 16 | 662 |
| collatz | 17 | 17 | 29 | 87 | 683 |

Sans gcc, les programmes sont plus lents, mais la compilation et les exécutables fondent :

| | C | Bref | Bref `--elf` | `brefc` |
|---|--:|--:|--:|--:|
| compiler (ms) | 50 | 55 | 2,8 | 1,2 |
| exécutable (octets) | 16000 | 16034 | 1519 | 1739 |

Et la taille du source, en caractères, sans espaces ni commentaires :

| | C | Bref |
|---|--:|--:|
| fib | 115 | 53 |
| crible | 182 | 118 |
| tri | 247 | 169 |
| matrices | 281 | 214 |
| collatz | 183 | 127 |

Pour refaire les mesures : `python3 bench/bench.py`, une quarantaine de secondes.

</details>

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
(afficher, lire, tirer au hasard) sont du code machine recopié depuis `gen_asm.py`.

## Limites

- Pas de nombres à virgule ni de fichiers, et du texte seulement pour l'afficher.
- Les tableaux ont une taille fixe, choisie à la compilation.
- `--asm`, `--elf` et `brefc` ne visent que Linux x86-64. Ailleurs, il faut passer par le C.
- clang devrait marcher, mais je n'ai testé qu'avec gcc.

## Tests

```sh
python3 test.py
python3 fuzz.py 300    # invente des programmes et compare toutes les façons de les compiler
```

Sous Linux x86-64, il leur faut aussi `as`, `ld` et `objcopy`.

## Licence

[MIT](LICENSE)

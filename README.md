# Bref

Un langage de programmation où chaque commande tient en une lettre. Un programme entier
peut s'écrire d'un bloc :

    fFACT,NtilN,2tr1termNcFACTsN,1tefMAINtpcFACT,10te

ou avec des espaces, quand on veut pouvoir le relire :

    # factorielle
    f FACT, N t
      i l N, 2 t  r 1 t  e
      r m N, c FACT, s N, 1 t
    e

    f MAIN t
      p c FACT, 10 t
    e

Les deux affichent 3628800. Les minuscules sont les commandes, les majuscules les noms.
`f` ouvre une fonction, `i` un si, `r` renvoie une valeur, `t` finit une instruction et `e`
un bloc. Les opérateurs passent devant : `m N, 3` veut dire N × 3, donc pas de parenthèses
ni de priorités à retenir. Il n'y a qu'un type, l'entier 32 bits.

## Essayer

Il faut Python 3 et gcc (ou clang).

    python3 bref.py run exemples/devine.brf      # compile et lance
    python3 bref.py build exemples/devine.brf    # crée ./devine
    python3 bref.py min exemples/devine.brf      # montre la version compacte

Sous Linux x86-64, `--elf` écrit l'exécutable directement, sans gcc ni rien d'autre :

    python3 bref.py run --elf exemples/fizzbuzz.brf

Le reste des options est dans `python3 bref.py`, et le langage au complet dans
[SPEC.md](SPEC.md).

## Le compilateur en Bref

`brefc.brf` est un compilateur Bref écrit en Bref. Il lit un programme et sort un
exécutable Linux :

    python3 amorce.py
    ./brefc < exemples/melange.brf > melange
    chmod +x melange && ./melange

`amorce.py` le compile une première fois avec `bref.py`, lui fait compiler son propre
source, recommence, et vérifie que les deux derniers résultats sont identiques. Les
fonctions de base (afficher, lire, tirer au hasard) sont du code machine recopié depuis
`gen_asm.py`.

## Vitesse

Cinq petits programmes, écrits de la même façon en C, en Bref et en Python. Temps médian en
millisecondes, lancement compris, sur un Ryzen 5 4600G avec gcc 13.3 (`-O2`) et Python 3.12 :

                  C      Bref     --elf     brefc    Python
    fib          24        28        66       111      1994
    crible      186       173       185       206       978
    tri         9.9       8.6        16        37      1116
    matrices    3.1       3.5       9.4        16       662
    collatz      17        17        29        87       683

« Bref » passe par gcc, donc il va à peu près aussi vite que le C ; les écarts de quelques
pour cent ne veulent rien dire. Les indices de tableaux sont vérifiés en Bref, pas en C.

Sans gcc, on perd en vitesse mais on gagne ailleurs :

                         C      Bref     --elf     brefc
    compiler (ms)       50        55       2.8       1.2
    exécutable (o)   16000     16034      1519      1739

La taille du source, en caractères, une fois les espaces et les commentaires retirés :

                  C      Bref
    fib         115        53
    crible      182       118
    tri         247       169
    matrices    281       214
    collatz     183       127

Pour refaire les mesures : `python3 bench/bench.py` (une quarantaine de secondes).

## Limites

- Pas de nombres à virgule, pas de chaînes en dehors de l'affichage, pas de fichiers.
- Les tableaux ont une taille fixe, choisie à la compilation.
- `--asm`, `--elf` et `brefc` ne visent que Linux x86-64. Ailleurs, il faut passer par le C.
- Le code produit sans gcc est plus lent, surtout avec `brefc`, qui n'optimise rien.
- clang devrait marcher, mais je n'ai testé qu'avec gcc.

## Tests

    python3 test.py
    python3 fuzz.py 300

Le second invente des programmes et vérifie que toutes les façons de les compiler donnent le
même résultat. Il lui faut aussi `as`, `ld` et `objcopy`.

## Licence

MIT

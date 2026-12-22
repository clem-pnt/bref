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

## Limites

- Pas de nombres à virgule, pas de chaînes en dehors de l'affichage, pas de fichiers.
- Les tableaux ont une taille fixe, choisie à la compilation.
- `--asm`, `--elf` et `brefc` ne visent que Linux x86-64. Ailleurs, il faut passer par le C.
- Le code produit sans gcc est plus lent : 1,6 à 2,5 fois sur mes deux essais de calcul,
  davantage avec `brefc`, qui n'optimise rien.
- clang devrait marcher, mais je n'ai testé qu'avec gcc.

## Tests

    python3 test.py
    python3 fuzz.py 300

Le second invente des programmes et vérifie que toutes les façons de les compiler donnent le
même résultat. Il lui faut aussi `as`, `ld` et `objcopy`.

## Licence

MIT

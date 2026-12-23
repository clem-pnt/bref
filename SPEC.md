# Bref : spécification v5

Bref, extension `.brf`. Seul type : `int` signé 32 bits. Notation préfixe.

## Lettres

| Lettre | Rôle | Mnémonique |   | Lettre | Rôle | Mnémonique |
|---|---|---|---|---|---|---|
| `f` | fonction | function |  | `a` | `+` | add |
| `v` | variable | variable |  | `s` | `-` | subtract |
| `g` | globale (préfixe) | global |  | `m` | `*` | multiply |
| `r` | retour | return |  | `d` | `/` | divide |
| `i` | si | if |  | `h` | `%` | horloge (arithmétique modulaire) |
| `y` | sinon | fourche du Y |  | `u` | `-x` | unaire |
| `w` | tant que | while |  | `l` | `<` | less |
| `t` | fin d'instruction / d'en-tête | terminate |  | `q` | `==` | equal |
| `e` | fin de bloc | end |  | `x` | `!=` | ressemble à ≠ |
| `c` | appel | call |  | `b` | `&&` | both |
| `p` | affichage (`pt` : un caractère) | print |  | `o` | `\|\|` | or |
| `k` | lecture d'un entier (`gk` : un octet) | keyboard |  | `n` | `!` | not |
| `z` | tableau | zone |  | `j` | sortie de boucle | jump |

Les 26 lettres sont attribuées. Certaines ont un second sens, sans ambiguïté, là où leur premier
sens n'est jamais possible :

| Lettre | Second sens | Mnémonique |
|---|---|---|
| `o` | « ou si » : `i A t ... o B t ... y ... e`, avec un seul `e` | or if |
| `q` | quitter le programme : `q CODE t` | quit |
| `k` | constante, au niveau du fichier : `k NOM, VALEUR t` | konstante |
| `j` | dans une expression : `jN` tire un entier au hasard de 0 à N-1 | jet de dé |
| `h` | en début d'instruction : `h GRAINE t` rend la suite de tirages reproductible | hasard |
| `z` | dans un en-tête : `f TRI, zT, N t` reçoit un tableau | |

Pas de lettre pour les autres comparaisons : `A > B` = `lB,A` ; `A <= B` = `nlB,A` ; `A >= B` = `nlA,B`.

## Lexique

```ebnf
nombre      = chiffre , { chiffre } ;                    (* décimal, 0 à 2147483647 *)
NOM         = "A".."Z" , { "A".."Z" | "0".."9" } ;
texte       = '"' , { caractère sauf " \ et saut de ligne | "\n" | '\"' | "\\" } , '"' ;
commentaire = "#" , { tout sauf fin de ligne } ;
blanc       = espace | tabulation | retour chariot | saut de ligne ;
```

- **Atome** = nombre ou NOM. **Virgule obligatoire** entre deux atomes consécutifs.
- **Virgule facultative** entre un atome et une lettre qui commence une expression (`aX,mY,2` = `aXmY,2`),
  et après `k` devant une expression (`ak,1` = `ak1`).
- **Toute autre virgule est une erreur** : `,,`  `,t`  `a,1`, virgule finale.
- Un blanc ne sépare rien : `a1 2` est une erreur, pas `a12` ni `a1,2`. Donc, une fois les
  commentaires retirés, supprimer tous les blancs ne change jamais le sens d'un programme valide.
- Exception : entre guillemets, tout compte (espaces, `#`, virgules).
- `1X` est refusé (deux atomes sans virgule).

## Grammaire

Les virgules sont vérifiées par le lexer, puis n'existent plus pour le parseur.

```ebnf
programme   = { fonction | globale | tableau | constante } ;
globale     = "v" , "g" , NOM , expr , "t" ;
tableau     = "z" , NOM , valeur , "t" ;                  (* taille *)
constante   = "k" , NOM , valeur , "t" ;
valeur      = expr faite seulement de nombres, de constantes définies plus haut et d'opérateurs ;
fonction    = "f" , NOM , { NOM | "z" , NOM } , "t" , { instr } , "e" ;

instr       = "v" , [ "g" ] , NOM , expr , "t"
            | "v" , case , expr , "t"
            | "r" , expr , "t"
            | "p" , [ "t" ] , expr , "t"
            | "p" , texte , "t"
            | appel , "t"
            | "j" , "t"                                  (* dans un "w" seulement *)
            | "i" , expr , "t" , { instr } , { "o" , expr , "t" , { instr } } , [ "y" , { instr } ] , "e"
            | "q" , expr , "t"
            | "h" , expr , "t"
            | "w" , expr , "t" , { instr } , "e" ;

case        = "z" , NOM , expr ;                         (* indice *)
expr        = nombre | NOM | "g" , NOM | "k" | "g" , "k" | case | appel
            | ( "n" | "u" | "j" ) , expr
            | ( "a"|"s"|"m"|"d"|"h"|"l"|"q"|"x"|"b"|"o" ) , expr , expr ;
appel       = "c" , NOM , { expr | "z" , NOM } ;        (* exactement les paramètres de NOM ; "z" pour un tableau *)
```

La grammaire est LL(1) une fois les arités connues (passe 1). `y` et `e` ne sont pas suivis de `t`.

## Sémantique

- **Fonctions** : globales au fichier, dans n'importe quel ordre, sans imbrication ni doublon.
  Sans `r`, une fonction rend 0. `MAIN` est obligatoire et sans paramètre.
- **Locales** : portée = la fonction entière, même créées dans un `i` ou un `w`. Valeur initiale 0.
  Lire une locale avant son premier `v` dans le texte est une erreur.
- **Globales** : créées une seule fois au niveau du fichier, initialisées dans l'ordre du texte
  avant `MAIN`. Dans une fonction, `vgX` ne fait qu'affecter. `X` et `gX` sont distinctes.
- **Tableaux** : créés au niveau du fichier, taille fixe, cases à 0, indices de 0 à taille-1.
  2^28 cases au plus, tous tableaux cumulés. `X`, `gX` et `zX` sont distinctes.
  Un indice hors limites arrête le programme (message sur stderr, code 1), sauf avec
  `--sans-verif`, où le comportement est alors indéfini.
  Dans `vzT,I,V`, l'indice est évalué et vérifié avant la valeur.
- **Tableaux en argument** : `cTRI,zNOTES,10` passe le tableau lui-même, pas une copie : la fonction
  modifie l'original. Sa taille l'accompagne, donc les indices restent vérifiés. Dans la fonction, un
  paramètre `zT` masque le tableau `T` du fichier.
- **Hasard** : `jN` rend 0 si N < 1. Sans `h`, la suite change à chaque exécution. Avec `h`, elle ne dépend que
  de la graine, et elle est identique pour toutes les sorties. Ne pas s'en servir pour des secrets.
- **Lecture** : `k` lit un entier sur l'entrée standard (séparateurs : blancs). Fin d'entrée ou
  texte qui n'est pas un entier 32 bits : arrêt avec message sur stderr, code 1.
- `gk` lit un octet (0 à 255), ou rend -1 en fin d'entrée. `k` laisse le séparateur qui suit l'entier :
  un `gk` placé juste après le lit.
- **Constantes** : calculées à la compilation, utilisables partout, même plus haut que leur définition
  (sauf dans une autre constante ou une taille de tableau). Une locale ou un paramètre ne peut pas
  porter le nom d'une constante ; fonctions, `gX` et `zX` le peuvent.
- **`q`** termine le programme, depuis n'importe quelle fonction ; la sortie en attente est écrite.
- **`j`** sort de la boucle `w` la plus proche.
- **Vérité** : 0 est faux, tout le reste est vrai. `l q x b o n` rendent 0 ou 1.
- **Ordre d'évaluation** : gauche à droite, garanti. `b` et `o` court-circuitent.
- **Débordement** : modulo 2^32 (si tu compiles le C généré à la main, garde `-fwrapv`).
- **Division** : tronque vers 0, `%` prend le signe du dividende. Diviser par 0, ou -2147483648
  par -1, est indéfini (en pratique, plantage).
- **Sortie** : `p` écrit l'entier et un saut de ligne. `pt` écrit un seul octet (valeur modulo 256),
  sans saut de ligne : `pt72t` affiche `H`, `pt10t` va à la ligne. `p"..."` écrit le texte en UTF-8, sans saut de
  ligne ajouté ; échappements : `\n`, `\"`, `\\`. Un texte n'est pas une valeur : il n'existe qu'après `p`. Le code de retour est celui de `MAIN`, sur 8 bits.

## Sorties du compilateur

`bref.py` produit un arbre, que deux générateurs traduisent avec la même sémantique :

- `gen_c.py` : C99 portable, optimisé par gcc ou clang (par défaut).
- `gen_asm.py` : assembleur x86-64 Linux sans libc, assemblé par `as` et `ld` (option `--asm`).
  `optim.py` passe avant : il retire les vérifications d'indices prouvées inutiles et allège les boucles.

- `gen_elf.py` : traduit la sortie de `gen_asm.py` en exécutable ELF, sans `as` ni `ld` (option `--elf`).

- `brefc.brf` : le même compilateur, écrit dans le langage. `./brefc < prog.brf > prog && chmod +x prog`.
  Mêmes programmes acceptés et mêmes positions d'erreur que `bref.py`, avec moins d'optimisations.
  `amorce.py` le construit et vérifie qu'il se recompile à l'identique ; à relancer si `gen_asm.py` change.

**Appels terminaux.** Comme en Scheme (R5RS), `r c F, ...` ne consomme pas de pile : la fonction laisse
sa place à F. C'est garanti avec `--asm`, `--elf` et `brefc`, sauf vers ou depuis une fonction de plus de
6 paramètres pour les deux premiers (un tableau compte pour deux). En C, c'est garanti pour une
fonction qui s'appelle elle-même ; vers une autre, cela dépend du compilateur C (gcc le fait en `-O2`).

`--asm`, `--elf` et `brefc` vont plus loin : `r a X, c F, ...` dans F devient aussi une boucle, et
`r m X, c F, ...` avec les deux premiers. Ailleurs, la profondeur de récursion n'est limitée que par la pile (8 Mio en général).

`fuzz.py` compare toutes les sorties sur des programmes aléatoires.

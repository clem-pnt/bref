#!/usr/bin/env python3
"""Tests : python3 test.py  (gcc et clang s'ils sont là, assembleur et code machine sous Linux x86-64)"""
import os, platform, re, shutil, subprocess, tempfile
from pathlib import Path
import sys
import amorce, fuzz, bref

sys.setrecursionlimit(20000)
ICI = Path(__file__).parent
ex = lambda n: (ICI / 'exemples' / n).read_text(encoding='utf-8')
MAIN = lambda corps: f"fMAINt{corps}e"

DIV = lambda a, b: (abs(a) // abs(b)) * (1 if (a < 0) == (b < 0) else -1)
MOD = lambda a, b: a - b * DIV(a, b)

def tirages(graine, bornes):
    """Même suite que j après h (splitmix32)."""
    out, m = [], 2**32 - 1
    for n in bornes:
        graine = x = (graine + 0x9E3779B9) & m
        x = (x ^ x >> 16) * 0x21F0AAAD & m
        x = (x ^ x >> 15) * 0x735A2D97 & m
        x ^= x >> 15
        out.append(x * n >> 32 if n > 0 else 0)
    return out


# (source, sortie attendue, code de retour[, entrée[, extrait de stderr]])
OK = [
    (ex('score.brf'), [], 24),
    (ex('premiers.brf'), [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 328], 0),
    (ex('recursion.brf'), [3628800, 6765, 0, 21, -1], 0),
    # tous les opérateurs
    (MAIN("pa7,3tps7,3tpm7,3tpd7,3tph7,3tpl3,7tpq7,7tpx7,7tpb1,2tpo0,2tpn0tpu5t"),
     [10, 4, 21, 2, 1, 1, 1, 0, 1, 1, 1, -5], 0),
    (MAIN("pdu7,2tphu7,2tpuu5tpnn7t"), [-3, -1, 5, 1], 0),
    (MAIN("p010t"), [10], 0),                                  # pas d'octal
    (MAIN("pa2147483647,1t"), [-2147483648], 0),               # débordement défini
    (MAIN("vX,5tvX,aXmX,2tpXt"), [15], 0),                     # virgule facultative devant une lettre
    (MAIN("i1tvX,7tepXt") , [7], 0),                           # locale créée dans un if
    (MAIN("i0tvX,7tepXt") , [0], 0),                           # branche non prise : 0
    ("vgX,1tfF,XtvX,aX,1trXte" + MAIN("vX,5tpcF,XtpXtpgXt"), [6, 5, 1], 0),
    (MAIN("pgZt") + "vgZ,9t", [9], 0),                         # globale déclarée plus bas
    ("vgA,2tvgB,mgA,cDEUXtfDEUXtr2te" + MAIN("pgBt"), [4], 0), # init non constante
    # ordre d'évaluation gauche -> droite
    ("vgN,0tfINCtvgN,agN,1trgNtefTROIS,A,B,Ctram100,Aam10,B,Cte"
     + MAIN("pcTROIS,cINC,cINC,cINCtpscINC,cINCtpagN,cINCtpsgN,ucINCt"), [123, -1, 11, 13], 0),
    ("fDIS,XtpXtrXte" + MAIN("pbcDIS,0,cDIS,1tpocDIS,1,cDIS,0t"), [0, 0, 1, 1], 0),  # court-circuit
    # k : lecture
    (ex('tri.brf'), [-7, 0, 3, 3, 12], 0, "5\n3 12 -7\n0 3"),
    (MAIN("pskktpak,1tpa1,kt"), [7, 6, 4], 0, "10 3 5 3"),
    (MAIN("pkt"), [-2147483648], 0, "-2147483648"),
    (MAIN("p1tpkt"), [1], 1, "", "fin de l'entree"),
    (MAIN("pkt"), [], 1, "2147483648", "entier 32 bits"),
    (MAIN("pkt"), [], 1, "12abc", "entier 32 bits"),
    # gk : lecture d'un octet ; k laisse le séparateur
    (MAIN("pgktpgktpgktpgkt"), [65, 195, 169, -1], 0, "Aé"),
    (MAIN("pktpgktpgktpktpgkt"), [12, 10, 88, -5, -1], 0, "12\nX -5"),
    (MAIN("vC,gktwn qC,u1tptaC,1tvC,gkte"), "IBM", 0, "HAL"),
    (MAIN("vX,3tvY,10tvX,sY,XtpXtvX,mY,XtpXtvX,aY,XtpXtvX,saX,Y,XtpXtvX,dm2,X,XtpXtvX,saY,1,sY,XtpX t"), [7, 70, 80, 10, 2, 3], 0),
    (ex('calcul.brf'), [36], 0, "12 * 3"), (ex('calcul.brf'), [-4], 0, "3 - 7"), (ex('calcul.brf'), [3], 0, "7 / 2"),
    (ex('calcul.brf'), "opération impossible\n", 2, "7 / 0"),
    # j, h : hasard
    *[(MAIN(f"h{g}t".replace("-", "u") + "".join(f"pj{n}t".replace("-", "u") for n in B)), tirages(g, B), 0)
      for B in [[6, 6, 100, 1, 0, -5, 2**31 - 1, 2**31 - 1, 1000]] for g in (0, 1, 42, -7)],
    (MAIN("vI,0twlI,20000tvX,j6tiol5,XlX,0tq9tevgA,agA,qX,5tvI,aI,1tepdgA,1000t") + "vgA,0t", [3], 0),
    ("zR,6tfF,XtvzR,X,azR,X,1te" + MAIN("vI,0twlI,60000tcF,j6tvI,aI,1tevI,0twlI,6tpdazR,I,500,1000tvI,aI,1te"), [10] * 6, 0),
    (MAIN("h1tpsj9,j9th1tvX,j9tpsX,j9t"), [(lambda a, b: a - b)(*tirages(1, [9, 9]))] * 2, 0),
    # tableaux en argument
    ("zA,3tzB,5tfMET,zT,I,VtvzT,I,Vte fLIS,I,zTtrzT,Ite" + MAIN("cMET,zA,1,7tcMET,zB,4,9tpcLIS,1,zAtpcLIS,4,zBtpzB,4tpzA,2t"), [7, 9, 9, 0], 0),
    ("zA,3tzT,9tfF,zTtpzT,3te" + MAIN("vzT,3,1tpzT,3tcF,zAt"), [1], 1, "", "indice 3 hors limites pour T (taille 3)"),
    ("zA,3tfF,zTtcG,zT,5tefG,zU,TtpzU,Tte" + MAIN("cF,zAt"), [], 1, "", "indice 5 hors limites pour U (taille 3)"),
    ("zA,2tfE,zX,zYtvzX,0,1tvzX,1,azX,0,zY,0tpzY,1te" + MAIN("cE,zA,zAt"), [2], 0),                       # même tableau deux fois
    ("zA,2tzB,3tfF,A,zX,B,zY,C,zZ,DtpAtpBtpCtpDtpzX,0tpzY,0tpzZ,2tvzZ,2,aD,zX,0te"                       # 10 mots : par la pile
     + MAIN("vzA,0,5tvzB,0,6tvzB,2,8tcF,1,zA,2,zB,3,zB,4tpzB,2t"), [1, 2, 3, 4, 5, 6, 8, 9], 0),
    ("zA,4tfS,zT,Nti nNtr0terazT,sN,1,cS,zT,sN,1te" + MAIN("vzA,0,1tvzA,3,5tpcS,zA,4t"), [6], 0),
    ("kT,3tzT,TtfT,T2,zTtrazT,0,T2te" + MAIN("pcT,T,zTt"), [3], 0),
    # o : « ou si »
    (MAIN("vI,0twlI,5tiqI,0tp10toqI,1tp11toqI,2tp12typ99tevI,aI,1te"), [10, 11, 12, 99, 99], 0),
    (MAIN("vI,0twlI,3tiqI,0tp1toqI,1tjtevI,aI,1tepIt"), [1, 1], 0),
    (MAIN("i0to0tep5t"), [5], 0),
    (MAIN("vX,7ti0t" + "".join(f"oqX,{k + 1000}tp{k}t" for k in range(300)) + "oqX,7tp1te"), [1], 0),
    # q : quitter, depuis n'importe où
    ("fFIN,Xtp\"fin\"tqXtp9te" + MAIN("w1tcFIN,42te"), "fin", 42),
    (MAIN("p1tqa256,3tp2t"), [1], 3), ("fF,Xtil9,Xtqu1tercFaX,1te" + MAIN("rcF,0t"), [], 255),
    ("vgA,cFtfFtp1tq4te" + MAIN("p2t"), [1], 4),
    # k : constantes, utilisables partout, même au-dessus de leur définition
    ("kN,3tkM,a mN,N,u1tzT,Mt" + MAIN("vzT,7,MtpzT,NtpzT,7tpaN,PtpuPtpsN,Pt") + "kP,sM,20t", [0, 8, -9, 12, 15], 0),
    ("kMINI,su2147483647,1tkB,nd7,2tkC,h u7,3tkD,l MINI,0t" + MAIN("pMINItpBtpCtpDtpsMINI,1tpuMINIt"), [-2**31, 0, -1, 1, 2**31 - 1, -2**31], 0),
    ("kX,5tfX,Ytraa X,Y,gXtevgX,XtzX,Xt" + MAIN("pcX,1tpzX,0t"), [11, 0], 0),    # espaces de noms séparés
    # divisions par des constantes, récursion terminale profonde
    *[(MAIN("".join(f"pdkt" .replace("k", f"k,{d}") + f"phk,{d}t" for d in ds)),
       [f(x, int(d.replace("u", "-"))) for d in ds for x in [X] for f in (DIV, MOD)], 0, f"{X} " * 2 * len(ds))
      for X in (0, 1, -1, 7, -7, 99999, 2**31 - 1, -2**31, -2**31 + 1) for ds in [["1", "2", "3", "5", "7", "8", "10", "641", "65536", "1000003", "2147483647", "u2", "u3", "u7", "u1024"]]],
    ("fSOMME,N,Ati nN t rA te r cSOMME, sN,1, aA,N te" + MAIN("pcSOMME,3000000,0t"), [(3000000 * 3000001 // 2 + 2**31) % 2**32 - 2**31], 0),
    # z : tableaux
    (ex('crible.brf'), [168], 0),
    ("zT,3t" + MAIN("vzT,0,5tvzT,azT,1,2,mzT,0,2tpzT,0tpzT,1tpzT,2t"), [5, 0, 10], 0),
    ("vgA,azT,0,4tvgT,8t" + MAIN("vzT,1,gTtpagAzT,1t") + "zT,2t", [12], 0),  # T et gT distincts
    ("zT,3t" + MAIN("p1tpzT,3t"), [1], 1, "", "ligne 1 : indice 3 hors limites pour T (taille 3)"),
    ("zT,3t" + MAIN("vzT,u1,5t"), [], 1, "", "indice -1"),
    # l'indice est évalué et vérifié avant la valeur
    ("zT,3tvgN,0tfINCtvgN,agN,1trgNte" + MAIN("vzT,cINC,cINCtpzT,1tvzT,cINC,gNtpzT,2t"), [2], 1, "", "indice 3"),
    ("zT,3tvgN,0tfINCtvgN,agN,1trgNte" + MAIN("vzT,cINC,gNtpzT,1tvzT,gN,cINCtpzT,1t"), [1, 2], 0),
    ("zT,3tfDIStp9tr1te" + MAIN("vzT,7,cDISt"), [], 1, "", "indice 7"),
    ("zT,3tfMETtvzT,0,9tr1te" + MAIN("pazT,0,cMETt"), [1], 0),
    # j : break
    (MAIN("vX,0tw1tvX,aX,1tiqX,5tjteepXt"), [5], 0),
    (MAIN("vX,0tw1ti0tyjteepXt"), [0], 0),
    (MAIN("vX,0twlX,3tw1tjtevX,aX,1tepXt"), [3], 0),          # ne sort que de la boucle interne
    # noms qui sont des macros ou mots-clés C
    ("fNULL,EOFtrEOFte" + MAIN("vINT,3tpcNULL,INTt"), [3], 0),
]
KO = [
    ("fF,zTte" + MAIN("cF,1t"), "tableau (argument 1"), ("zA,1tfF,zTte" + MAIN("cF,zA,0t"), "'t' attendu"),
    ("fF,zTte" + MAIN("cF,zAt"), "non déclaré"), ("fF,zT,zTte" + MAIN(""), "en double"), ("fFzte" + MAIN(""), "nom de tableau"),
    ("fF,zTtefGtpzT,0te" + MAIN(""), "non déclaré"), ("zA,1tfF,Xte" + MAIN("cF,zAt"), "expression attendue"),
    ("fF,zTtpTte" + MAIN(""), "avant toute"), ("fMAIN,zTte", "MAIN sans"), ("fF,zTte" + MAIN("cFt"), "tableau (argument 1"),
    ("vgX,zTtfF,zTte" + MAIN(""), "non déclaré"), ("fF,zTtevgX,zT,0t" + MAIN(""), "non déclaré"),
    ("kX,j5t" + MAIN(""), "constante attendue"), (MAIN("pjt"), "expression attendue"), (MAIN("ht"), "expression attendue"), (MAIN("h1"), "'t' attendu"),
    (MAIN("vX,jt"), "expression attendue"), (MAIN("j6t"), "en dehors"),
    ("kX,1tkX,2t" + MAIN(""), "déjà définie"), ("kX,Yt" + MAIN(""), "inconnue"), ("kX,Xt" + MAIN(""), "inconnue"),
    ("kX,YtkY,1t" + MAIN(""), "inconnue"), ("kX,gAtvgA,1t" + MAIN(""), "constante attendue"), ("kX,kt" + MAIN(""), "constante attendue"),
    ("kX,cMAINt" + MAIN(""), "constante attendue"), ("kX,a1,d1,0t" + MAIN(""), "division impossible"),
    ("kX,h su2147483647,1,u1t" + MAIN(""), "division impossible"), ("kX,1" + MAIN(""), "'t' attendu"), ("k1,1t" + MAIN(""), "nom de constante"),
    ("kX,1t" + MAIN("vX,2t"), "est une constante"), ("kX,1tfF,Y,Xte" + MAIN(""), "est une constante"),
    ("fF,Xte" + MAIN("") + "kX,1t", "est une constante"), ("fF,XtvX,1te" + MAIN("") + "kX,1t", "est une constante"),
    ("zT,Nt" + MAIN("") + "kN,1t", "inconnue"), ("kN,u1tzT,Nt" + MAIN(""), "taille invalide"), (MAIN("kX,1t"), "instruction attendue"),
    (MAIN("o1te"), "instruction attendue"), (MAIN("i1tyo1tee"), "instruction attendue"), (MAIN("w1to1tee"), "instruction attendue"),
    (MAIN("i1toe"), "expression attendue"), (MAIN("i1to1tp1t"), "'e' manquant"), (MAIN("qt"), "expression attendue"), (MAIN("q1"), "'t' attendu"),
    (MAIN("pa1,,2t"), "virgule superflue"), (MAIN("pX,t"), "virgule superflue"),
    (MAIN("pa,1,2t"), "virgule superflue"), (MAIN("p1t") + ",", "virgule superflue"),
    ("fMAINtr1te1,", "virgule superflue"),
    (MAIN("v1X,2t"), "virgule manquante"), (MAIN("pa1 2t"), "virgule manquante"),
    (MAIN('p"abct'), "guillemet non fermé"), (MAIN('p"ab\ncd"t'), "guillemet non fermé"),
    (MAIN('p"a\\"t'), "guillemet non fermé"), (MAIN('p"\\q"t'), "échappement"),
    (MAIN('p"a",t'), "virgule superflue"), (MAIN('p,"a"t'), "virgule superflue"),
    (MAIN('vX,"a"t'), "expression attendue"), (MAIN('r"a"t'), "expression attendue"),
    (MAIN('pt"a"t'), "expression attendue"), (MAIN('p"a""b"t'), "'t' attendu"),
    (MAIN("ptt"), "expression attendue"), (MAIN("pt,1t"), "virgule superflue"),
    (MAIN("jt"), "en dehors"), (MAIN("i1tjte"), "en dehors"), (MAIN("w1tjtejt"), "en dehors"),
    (MAIN("pzT,0t"), "tableau 'T' non déclaré"), (MAIN("zT,3t"), "instruction attendue"),
    ("zT,0t" + MAIN(""), "taille invalide"), ("zT,268435456tzU,1t" + MAIN(""), "taille invalide"),
    ("zT,s1,2t" + MAIN(""), "taille invalide"), ("zT,t" + MAIN(""), "virgule superflue"), ("zTt" + MAIN(""), "constante attendue"), ("zT,1tzT,2t" + MAIN(""), "déjà déclaré"),
    ("zT,1" + MAIN(""), "'t' attendu"), ("zT,1t" + MAIN("pzTt"), "expression attendue"),
    ("vgA,1" + MAIN(""), "'t' attendu"), ("zT,1t" + MAIN("pTt"), "avant toute"),
    (MAIN("pk,t"), "virgule superflue"), (MAIN("p,kt"), "virgule superflue"), (MAIN("kt"), "instruction attendue"), (MAIN("pg,kt"), "virgule superflue"), (MAIN("vgk,1t"), "nom de globale"),
    (MAIN("p$t"), "interdit"), (MAIN("p2147483648t"), "trop grand"),
    (MAIN("p" + "9" * 5000 + "t"), "trop grand"),
    (MAIN("pXt"), "avant toute affectation"), (MAIN("vX,aX,1t"), "avant toute affectation"),
    (MAIN("pgXt"), "non déclarée"), (MAIN("cFt"), "inconnue"),
    ("fF,A,Bte" + MAIN("cF,1t"), "attend 2 argument(s), 1"), ("fF,Ate" + MAIN("cF,1,2t"), "'t' attendu"),
    ("fF,A,Ate" + MAIN(""), "en double"), ("fFtefFte" + MAIN(""), "déjà définie"),
    ("vgX,1tvgX,2t" + MAIN(""), "déjà déclarée"), ("vgA,gBtvgB,1t" + MAIN(""), "avant son init"),
    ("fMAIN,Xte", "MAIN sans"), ("", "MAIN sans"), ("fMAINtp1t", "'e' manquant"),
    (MAIN("i1tp1t"), "'e' manquant"), (MAIN("w1typ1te"), "instruction attendue"),
    (MAIN("p1te"), "attendu"), (MAIN("fFte"), "instruction attendue"), ("vX,1t" + MAIN(""), "globale"),
    (MAIN("a1,2t"), "instruction attendue"),
]

OK += [     # pt : caractères (sortie attendue en texte brut)
    (ex('fizzbuzz.brf'), "1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz 16 17 Fizz 19 Buzz Fizz 22 23 Fizz Buzz 26 Fizz 28 29 FizzBuzz \n", 0),
    (MAIN("pt72tpt105tpt10tp42tpt33t"), "Hi\n42\n!", 0),
    (ex('bonjour.brf'), "Bonjour ! Quel âge as-tu ? Majeur dans (années) : 8\n", 0, "10"),
    (ex('bonjour.brf'), "Bonjour ! Quel âge as-tu ? Tu es majeur·e.\n", 0, "40"),
    # pièges : # , espaces, %, trigraphes C, chiffre après un octal, échappements, vide, emoji
    (MAIN(r'p"a # b,, %d%n ??/ ??= \\n \"x\" é7€1😀\n0"tp""tp"te"t'),
     'a # b,, %d%n ??/ ??= \\n "x" é7€1😀\n0te', 0),
    (MAIN('p"' + "abc" * 30000 + '"t'), "abc" * 30000, 0),
    (MAIN("pt321tpta48,7tvX,65tptXtptu191t"), "A7AA", 0),           # modulo 256
    (MAIN("vN,0twlN,70000tpt120tvN,aN,1te"), "x" * 70000, 0),            # plus que le tampon
]
OK += [     # deux indices faux : le premier dans l'ordre d'évaluation arrête le programme
    ("zT,3tzR,3t" + MAIN("vX,9tvzT,X,zR,8t"), [], 1, "", "indice 9 hors limites pour T"),
    ("zT,3tzR,3t" + MAIN("vX,9tvzT,zR,X,zR,8t"), [], 1, "", "indice 9 hors limites pour R"),
    ("zT,3tzR,3t" + MAIN("vX,9tpazT,X,zR,8t"), [], 1, "", "pour T"),
    ("zT,3tzR,3tfF,A,BtraA,Bte" + MAIN("vX,9tpcF,zT,X,zR,8t"), [], 1, "", "pour T"),
    # indices de boucle : le dernier bon, puis le premier mauvais
    ("zT,5t" + MAIN("vI,0twlI,5tvzT,I,mI,ItvI,aI,1tepzT,4tvI,1twlI,6tpzT,sI,1tvI,aI,1te"), [16, 0, 1, 4, 9, 16], 0),
    ("zT,5t" + MAIN("vI,3twlI,6tpItpzT,ItvI,aI,1te"), [3, 0, 4, 0, 5], 1, "", "indice 5 hors"),
    ("zT,5t" + MAIN("vI,2twlu2,ItpzT,ItvI,sI,1te"), [0, 0, 0], 1, "", "indice -1 hors"),
    # appels terminaux : vers soi (arguments échangés, tableau, locale remise à 0), et vers une autre, avec plus ou moins d'arguments
    ("fF,A,B,NtinNtrsmA,3,BtercF,B,A,sN,1te" + MAIN("pcF,5,7,1000001t"), [16], 0),
    ("zT,3tzU,2tfF,zA,NtinNtrzA,1tevzA,1,aNzA,1trcF,zA,sN,1te" + MAIN("pcF,zT,3000tpcF,zU,2t"), [4501500, 3], 0),
    ("fF,S,NtinNtrSteiqN,3tvX,1tercF,aS,X,sN,1tefG,NtinNtr0teiqN,3tvX,1teraX,cG,sN,1te" + MAIN("pcF,0,1000001tpcG,40000t"), [1, 1], 0),
    ("fP,NtinNtr1tercI,sN,1,2,3te" + "fI,N,A,BtinNtraA,BtercP,sN,1te" + MAIN("pcP,1000000tpcP,1000001t"), [1, 5], 0),
    # accumulateur : somme et produit, appel à gauche ou au milieu, effets dans l'ordre
    ("fF,NtinNtr0teraN,cF,sN,1tefG,NtinNtr0teracG,sN,1,Nte" + MAIN("pcF,40000tpcG,40000t"), [800020000, 800020000], 0),
    ("fF,NtilN,2tr1termN,cF,sN,1te" + MAIN("pcF,12t"), [479001600], 0),
    ("vgA,0tfETtvgA,agA,1trgAtefF,NtinNtrm100gAteramNcET,cF,sN,1tefG,NtinNtr0teracG,sN,1cETte" + MAIN("pcF,3tvgA,0tpcG,3t"), [310, 6], 0),
    ("fF,A,B,NtinNtrAteraB,cF,B,A,sN,1te" + MAIN("pcF,5,7,5t"), [38], 0),
    # globale lue après l'appel ; appel terminal à une autre fonction malgré l'accumulateur
    ("vgA,0tfF,NtvgA,agA,1tinNtr0teracF,sN,1gAte" + MAIN("pcF,3t"), [12], 0),
    ("fP,NtinNtr0teiqN,4traN,cP,sN,2tercI,sN,1te" + "fI,NtrcP,sN,1te" + MAIN("pcP,10000000t"), [4], 0),
    # valeur non nulle, puis relue ; somme qui se relit ; indice rangé dans la destination
    (MAIN("vX,ktiXtvX,ktixX,0tp1typ2teet"[:-1]), [2], 0, "5 0"),
    (MAIN("vS,ktvX,ktvS,aS,aX,StpSt"), [11], 0, "3 5"),
    ("zT,5t" + MAIN("vzT,2,7tvI,ktvX,ktvI,sX,zT,ItpIt"), [93], 0, "2 100"),
    # variable dont l'optimiseur retire la seule affectation : elle vaut 0
    ("fG,NtinNtr0tei0tvC,5teiCtr1teraN,cG,sN,1tefF,Nti0tvC,5teiCtr1teraC,Nte" + MAIN("pcG,4tpcF,ktpcF,8t"), [10, 7, 8], 0, "7"),
    # si sans saut : compteurs, négation, maximum, minimum, case relue après un appel qui la change
    (MAIN("vX,ktvA,0tvB,0tvC,9tvI,0twlI,5tilI,XtvA,aA,1teinlI,XtvB,aB,1teinqI,XtvC,sC,1tevI,aI,1tepAtpBtpCt"), [2, 3, 5], 0, "2"),
    (MAIN("vM,ktvN,MtvI,0twlI,4tvX,ktilM,XtvM,XteilX,NtvN,XtevI,aI,1tepMtpNt"), [9, -7], 0, "3 -7 9 -2 4"),
    ("zT,4t" + MAIN("vI,0twlI,4tvzT,I,ktvI,aI,1tevM,zT,0tvI,0twlI,4tilM,zT,ItvM,zT,ItevI,aI,1tepMtvK,0tvI,0twlI,4tilzT,I,zT,KtvK,ItevI,aI,1tepKt"), [8, 3], 0, "5 8 2 1"),
    ("zT,2tfFtvzT,1,50tr9te" + MAIN("vzT,1,ktvI,ktvM,0tilzT,I,cFtvM,zT,ItepMtilzT,I,60tvM,aM,1tepMt"), [50, 51], 0, "3 1"),
    ("zT,3tvgA,4t" + MAIN("vM,ktvI,ktilM,gAtvM,gAtepMtilI,MtpMteilM,ItvM,zT,ItepMt"), [4, 4, 4], 0, "1 3"),
    ("zT,3t" + MAIN("vM,ktvI,ktilM,ItvM,zT,ItepMt"), [], 1, "1 7", "ligne 1 : indice 7 hors limites pour T (taille 3)"),
    (MAIN("vX,ktvN,0tvI,0twlI,4tilI,XtvX,aX,1tyvX,sX,2tevN,aN,XtvI,aI,1tepXtpNt"), [-8, -20], 0, "0"),
    ("zT,3tfF,A,B,C,D,E,GtvQ,GtvG,Qtram10am10am10am10am10,A,B,C,D,E,Gte" + MAIN("vzT,0,1tvzT,1,2tvzT,2,3tvI,ktpcF,1,2,3,4,5aamzT,IzTaI,1mzTaI,1zTaI,2mzT,IzTaI,2t"), [123461], 0, "0"),
    # brefc : divisions par une constante, signes et bords
    (MAIN("vX,ktpdX,3tphX,3tpdX,7tphX,7tpdX,641tphX,1000003tpdX,2147483647tphX,2147483647tpdX,1500000000tphX,1073741825tpdX,10tphX,6t"),
     [-715827882, -2, -306783378, -2, -3350208, -477207, -1, -1, -1, -1073741823, -214748364, -2], 0, "-2147483648"),
    (MAIN("vX,ktpdX,3tphX,7tphX,2147483647tpdX,1073741825tpdX,1000000007t"), [715827882, 1, 0, 1, 2], 0, "2147483647"),
    # brefc : fonctions recopiées, noms qui se croisent, arguments calculés, tableau du même nom
    ("fG,X,Ytram10,X,YtefF,Y,XtracG,X,YcG,aX,1mY,2te" + MAIN("vX,ktvY,ktpcF,X,YtpcG,Y,XtpcG,cG,Y,2cG,3,XtpXtpYt"), [131, 57, 557, 7, 5], 0, "7 5"),
    ("zT,3tzU,2tfL,ItrzT,ItefF,zT,ItracL,IzT,Ite" + MAIN("vzT,1,7tvzU,1,5tpcF,zU,1tpcF,zU,2t"), [12], 1, "", "indice 2 hors limites pour T (taille 2)"),
    ("zT,3tfL,ItrzT,Ite\nvgA,cL,5tfMAINtpgAte", [], 1, "", "ligne 1 : indice 5 hors limites pour T (taille 3)"),
    ("fMIN,A,BtilA,BtrAterBtefMAX,A,BtilA,BtrBterAte" + MAIN("vA,ktvB,ktpcMIN,cMAX,A,BcMIN,sA,1,9tpcMAX,sB,AcMAX,3,cMIN,B,AtpcMIN,9,cMIN,8,cMIN,7,cMIN,A,6t"), [3, 4, 4], 0, "4 6"),
    ("fF,NtrbN,aN,cF,sN,1tefG,NtracF,NcF,aN,1te" + MAIN("pcG,4t"), [2], 0),
    (MAIN("vX,ktpdX,2147483626tphX,2147483626t"), [0, 2147483625], 0, "2147483625"),
    ("zT,3tfMAINtpgAtevgA,zT,5t", [], 1, "", "ligne 1 : indice 5 hors limites pour T (taille 3)"),
    # brefc : sortie immédiate avant la sauvegarde des registres, compteurs
    ("fF,N,AtilN,1trmA,2teiqN,50tracF,3,A,AtevS,0tvI,0twlI,NtvS,aS,ItvI,aI,1teracF,sN,1,A,Ste" + MAIN("vX,3tpcF,51,XtpXt"), [1288, 3], 0),
    (MAIN("vA,0tvB,0tvC,9tvD,1tvE,2tvF,3tvG,4tvI,0twlI,9tiqhI,3,0tvA,aA,1teixI,4tvB,sB,1teilI,5tvG,aG,1tevC,aC,GtvD,aD,CtvE,aE,DtvF,aF,EtvI,aI,1tepAtpBtpCtpFt"), [3, -8, 80, 4762], 0),
    # brefc : récursion recopiée dans elle-même, cases de pile et locales mêlées, appel terminal sur place
    ("fF,N,AtilN,1trAtevX,cF,sN,1mA,2tvY,acF,sN,2aA,X,XtrsY,mX,3te" + MAIN("pcF,6,1t"), [-107409], 0),
    ("fF,A,B,NtvX,aA,1tinNtrsmX,10,BtercF,B,X,sN,1te" + MAIN("pcF,5,7,1000001t"), [4500074], 0),
    ("zU,3tfF,N,zT,AtinNtraA,zT,1tevzT,1,aA,zT,1trcF,sN,1zT,hzT,1,1000te" + MAIN("vzU,1,3tpcF,2000,zU,1t"), [999504], 0),
    ("fF,N,Atrb0lN,cF,N,AtefG,AtracF,A,1,Ate" + MAIN("pcG,4t"), [4], 0),
    ("fA,M,NtinMtraN,1teinNtrcA,sM,1,1tercA,sM,1cA,M,sN,1te" + MAIN("pcA,2,9t"), [21], 0),
    # brefc : une variable ne reprend pas une case prêtée à une recopie plus haut dans la boucle
    ("fG,N,AtilN,1trAteraNcG,sN,1aA,Ate" + MAIN("vA,1tvB,1tvC,1tvS,0tvI,0twlI,3tvS,aS,cG,aI,2aI,1tvA,mA,mA,AtvB,mB,mB,BtvC,mC,mC,CtilI,1tvX,77tepXtvI,aI,1tepStpaA,aB,Ct"), [77, 77, 77, 87, 3], 0),
    # brefc : l'appel terminal sur place rend bien ses registres à l'appelant
    ("fF,N,AtvI,0twlI,3tvA,aA,ItvI,aI,1teiNtrcF,sN,1,AterAte" + MAIN("vI,0tvS,0twlI,4tvS,aS,cF,3,ItvI,aI,1tepStpIt"), [54, 4], 0),
    # brefc : globale initialisée par une fonction recopiée
    ("fAB,XtilX,0truXterXtefDEUX,XtracAB,mX,2cAB,aX,1tevgA,cDEUX,u7tvgB,acAB,ugAgAt" + MAIN("pgAtpgBt"), [20, 40], 0),
    # brefc : arguments au-delà des registres, permutés par l'appel terminal ; tableaux échangés, à cheval sur la pile
    ("fF,N,A,B,C,D,E,GtinNtraaaaamA,100000mB,10000mC,1000mD,100mE,10,GtercF,sN,1,B,C,D,E,G,aA,Nte" + MAIN("pcF,7,1,2,3,4,5,6t"), [888889], 0),
    ("zT,3tzU,3tfF,N,A,B,C,zT,zUtinNtraaA,mB,2mC,3teraazT,hN,3cF,sN,1,B,C,A,zU,zT,Nte" + MAIN("vzT,0,5tvzT,1,6tvzT,2,7tvzU,0,10tvzU,1,20tvzU,2,30tpcF,8,1,2,3,zT,zUt"), [152], 0),
    # brefc : accumulateur, avec des termes des deux côtés des appels
    ("fG,N,XtilN,1trXteraX,acG,sN,1aX,1aN,cG,sN,2,Xte" + MAIN("pcG,9,3t"), [1394], 0),
    # brefc : conditions emboîtées
    ("fF,A,B,CtiboA,BnbB,Ctp1typ0teinoA,bB,nCtp1typ0teibolA,2qB,1oxC,0lA,1tp1typ0tee" + MAIN("vA,0twlA,3tvB,0twlB,2tvC,0twlC,2tcF,A,B,CtvC,aC,1tevB,aB,1tevA,aA,1te"), [0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1], 0),
    # brefc : nombres sur un ou quatre octets
    (MAIN("vX,ktpaX,127tpaX,128tpsX,128tpsX,129tpmX,127tpmX,u128tpmX,128tplX,127tplX,128tplu129,XtvX,aX,127tpXtvX,sX,128tpXtvX,su128,XtpXt"), [-1, 0, -256, -257, -16256, 16384, -16384, 1, 1, 1, -1, -129, 1], 0, "-128"),
    # h dans une fonction sans appel : ses registres sont gardés
    ("fF,A,Bth7tvC,aA,BtvD,mC,2th9traaA,BaC,Dte" + MAIN("paj1cF,3,4t"), [28], 0),
    # calcul posé dans sa destination, que la suite relit
    ("zT,3t" + MAIN("vzT,1,6tvzT,2,5tvX,ktvI,ktvX,amzT,I,zT,2,mX,zT,1tpXt"), [48], 0, "3 1"),
    ("zT,3t" + MAIN("vzT,1,6tvX,ktvX,smzT,X,3,mX,XtpXt"), [17], 0, "1"),
    # petites fonctions recopiées : ordre des arguments, globales, arrêt, récursion profonde
    ("vgA,1tfINCtvgA,agA,1trgAtefF,X,YtilX,YtrsX,YteramX,10,Yte" + MAIN("pcF,cINC,cINCtpcF,cINC,1tpcF,agA,cINC,cINCt"), [-1, 41, 96], 0),
    ("zT,3tfF,XtrzT,XtefG,XtiXtrcF,Xteru1te" + MAIN("pcG,0tpcG,2tpcG,3t"), [-1, 0], 1, "", "indice 3 hors"),
    ("fS,NtinNtr0teraN,cS,sN,1te" + MAIN("pcS,50000t"), [1250025000], 0),
    ("fA,M,NtinMtraN,1teinNtrcA,sM,1,1tercA,sM,1,cA,M,sN,1te" + MAIN("pcA,2,6tpcA,3,3t"), [15, 61], 0),
    # globale passée en argument puis modifiée ; X - 10 qui déborde ; deux résultats possibles ; argument calculé dans une boucle
    ("vgA,1tfINCtvgA,agA,1trgAtefD,A,BtrsB,Ate" + MAIN("pcD,gA,cINCt"), [1], 0),
    ("zT,12tfF,Xtiblu1,sX,10lX,12tpzT,Xter0te" + MAIN("vX,cF,11tvX,cF,kt"), [0], 1, "-2147483643", "indice -2147483643 hors"),
    ("zT,5tfF,XtilX,1tr0ter9te" + MAIN("pzTcF,ktpzTcF,kt"), [0], 1, "0 1", "indice 9 hors"),
    ("fF,XtrsmX,6,X" + "te" + MAIN("vI,0twlI,4tpcFmI,ItvI,aI,1te"), [0, 5, 20, 45], 0),
    # indice changé juste avant j
    ("zT,5t" + MAIN("vI,0twlI,3tvI,aI,1tiqI,2tvI,9tjteepzT,It"), [], 1, "", "indice 9 hors"),
    # divisions par une puissance de deux, positives et négatives
    (MAIN("vX,u9twlX,10tpdX,2tphX,2tpdX,8tphX,8tpdX,u4tphX,u4tvX,aX,9te"),
     [-4, -1, -1, -1, 2, -1, 0, 0, 0, 0, 0, 0, 4, 1, 1, 1, -2, 1], 0),
]
OK += [     # lecture et sorties volumineuses, limites de k
    (MAIN("pktpktpkt"), [5, -6, 7], 0, "+5\t-6\r\n\v 0007"),
    *[(MAIN("p1tpkt"), [1], 1, mot, "entier 32 bits") for mot in ("-", "+", "--5", "5-", "-2147483649", "9" * 60)],
    (MAIN("vN,ktwNtpktvN,sN,1te"), list(range(10**9, 10**9 + 20000)), 0,
     "20000 " + " ".join(map(str, range(10**9, 10**9 + 20000)))),
    # plus de locales que de registres, 8 paramètres
    ("fF,A,B,C,D,E,G,H,ItvJ,aA,BtvK,sC,DtvA,mA,2tpAtpBtpCtpDtpEtpGtpHtpItpJtpKtrsaA,JaI,Kte"
     + MAIN("pcF,1,2,3,4,5,6,7,8t"), [2, 2, 3, 4, 5, 6, 7, 8, 3, -1, -2], 0),
]

ccs = [c for c in ('gcc', 'clang') if shutil.which(c)]
assert ccs, "ni gcc ni clang"
asm = (platform.system(), platform.machine()) == ('Linux', 'x86_64')
AVERT = ['-Wall', '-Wextra', '-Werror', '-Wno-unused-value', '-Wno-overflow', '-Wno-unused-parameter',
         '-Wno-unused-but-set-variable', '-Wno-infinite-recursion', '-pedantic']


def verifier(cas):
    (src, sortie, code, *reste), sorte = cas
    entree, err = (reste + ["", ""])[:2]
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, 'prog')
        if sorte == 'asm':
            bref.compiler_asm(bref.assembler(src), exe)
        elif sorte == 'brefc':
            etat, octets = amorce.compiler(fuzz.BREFC, src)
            assert etat == 0, (octets[:200], src)
            amorce.ecrire(exe, octets)
        elif sorte == 'elf':
            for verif in (False, True):
                fuzz.memes_octets(bref.assembler(src, verif), d)
            bref.compiler_elf(bref.assembler(src), exe)
        else:
            c, mini = bref.transpiler(src), bref.compacter(bref.lexer(src))
            sans_ligne = lambda c: re.sub(r'("[A-Z0-9]+", )\d+\)', r'\1L)', c)
            assert not set(re.sub(r'"(\\.|[^"\\])*"', '', mini)) & set(' \n#') and sans_ligne(bref.transpiler(mini)) == sans_ligne(c), src
            subprocess.run([sorte, *bref.CFLAGS, *AVERT, '-x', 'c', '-', '-o', exe], input=c, text=True, check=True)
        r = subprocess.run([exe], input=entree, capture_output=True, encoding='utf-8', errors='replace', timeout=10)
    recu = r.stdout if isinstance(sortie, str) else [int(x) for x in r.stdout.split()]
    assert (recu, r.returncode) == (sortie, code), (sorte, src, r)
    assert err in r.stderr and bool(err) == bool(r.stderr), (sorte, src, r)


sortes = ccs + ['asm', 'elf', 'brefc'] * asm
if asm:
    fuzz.preparer()
with fuzz.pool() as p:
    list(p.map(verifier, [(cas, s) for cas in OK for s in sortes]))
for src, attendu in KO:
    try:
        bref.transpiler(src)
    except bref.Erreur as e:
        assert attendu in str(e), (src[:60], str(e))
        if asm:                                         # brefc : même erreur, au même endroit
            etat, sortie = amorce.compiler(fuzz.BREFC, src)
            position = str(e)[:str(e).index(': ') + 2]
            assert etat == 1 and sortie.decode().startswith(position), (src[:60], str(e), etat, sortie[:200])
    else:
        raise AssertionError(f"accepté à tort : {src[:60]}")
print(f"OK : {len(OK)} programmes ({', '.join(sortes)}), {len(KO)} erreurs détectées")
if asm:
    print("C, code machine et brefc identiques sur %d programmes aléatoires" % sum(fuzz.comparer(60)))

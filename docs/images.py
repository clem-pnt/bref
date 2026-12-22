#!/usr/bin/env python3
"""Dessine les images du README (il faut pycairo et la police Fira)."""
import math, os
import cairo

ICI = os.path.dirname(os.path.abspath(__file__))
MODES = {
    'clair': dict(fond='#ffffff', encre='#191919', gris='#666666', grille='#e7e7e7',
                  bleu='#257de0', orange='#f47230', vert='#00b894'),
    'sombre': dict(fond='#0d1117', encre='#efefef', gris='#9c9c9c', grille='#303030',
                   bleu='#338ced', orange='#e76624', vert='#00a888'),
}
CODE = 'fFACT,NtilN,2tr1termNcFACTsN,1tefMAINtpcFACT,10te'
# millisecondes, de bench/bench.py : Bref, C, Python
TEMPS = {'fib': (28, 24, 1994), 'crible': (173, 186, 978), 'tri': (8.6, 9.9, 1116),
         'matrices': (3.5, 3.1, 662), 'collatz': (17, 17, 683)}


def couleur(ctx, hexa):
    ctx.set_source_rgb(*(int(hexa[k:k + 2], 16) / 255 for k in (1, 3, 5)))


def texte(ctx, x, y, txt, police, teinte, ancre=0.0):
    """Écrit txt, ligne de base en y. ancre : 0 à gauche, .5 centré, 1 à droite. Rend la largeur."""
    famille, taille = police.rsplit(' ', 1)
    gras = famille.endswith(' Bold')
    ctx.select_font_face(famille.removesuffix(' Bold'), cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if gras else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(float(taille.removesuffix('px')))
    large = ctx.text_extents(txt).x_advance
    couleur(ctx, teinte)
    ctx.move_to(x - large * ancre, y)
    ctx.show_text(txt)
    return large


def rond(ctx, x, y, rayon, teinte):
    couleur(ctx, teinte)
    ctx.new_path()
    ctx.arc(x, y, rayon, 0, 2 * math.pi)
    ctx.fill()


def image(nom, large, haut, dessin):
    for mode, c in MODES.items():
        with cairo.SVGSurface(os.path.join(ICI, f'{nom}-{mode}.svg'), large, haut) as s:
            s.set_document_unit(cairo.SVGUnit.PX)
            dessin(cairo.Context(s), c)


def titre(ctx, c):
    for k, (lettre, sens) in enumerate([('b', 'et'), ('r', 'renvoyer'), ('e', 'fin'), ('f', 'fonction')]):
        x = 440 + (k - 1.5) * 150
        texte(ctx, x, 150, lettre, 'Fira Mono Bold 170px', c['bleu'], .5)
        texte(ctx, x, 196, sens, 'Fira Sans 19px', c['gris'], .5)
    pas = texte(ctx, -999, 0, '0', 'Fira Mono 21px', c['encre'])
    for k, l in enumerate(CODE):
        genre = 'bleu' if l.islower() else 'encre' if l.isupper() else 'gris'
        texte(ctx, 440 + (k - len(CODE) / 2) * pas, 262, l,
              'Fira Mono Bold 21px' if l.islower() else 'Fira Mono 21px', c[genre])


def vitesse(ctx, c):
    gauche, droite, haut, pas = 110, 850, 78, 44
    pos = lambda ms: gauche + (droite - gauche) * math.log10(ms) / math.log10(3000)
    x = gauche
    for nom, teinte in (('Bref', 'bleu'), ('C', 'orange'), ('Python', 'vert')):
        rond(ctx, x + 6, 21, 6, c[teinte])
        x += 20 + texte(ctx, x + 18, 26, nom, 'Fira Sans 15px', c['encre']) + 24
    texte(ctx, droite, 26, 'plus à gauche = plus rapide', 'Fira Sans 14px', c['gris'], 1)
    bas = haut + pas * (len(TEMPS) - 1) + 26
    ctx.set_line_width(1)
    for ms, nom in ((1, '1 ms'), (10, '10 ms'), (100, '100 ms'), (1000, '1 s')):
        couleur(ctx, c['grille'])
        ctx.move_to(round(pos(ms)) + .5, haut - 26)
        ctx.line_to(round(pos(ms)) + .5, bas)
        ctx.stroke()
        texte(ctx, pos(ms), bas + 22, nom, 'Fira Sans 14px', c['gris'], .5)
    for k, (nom, (bref, cc, python)) in enumerate(TEMPS.items()):
        y = haut + k * pas
        texte(ctx, gauche - 20, y + 5, nom, 'Fira Mono 15px', c['encre'], 1)
        for ms, teinte in ((python, 'vert'), (cc, 'orange'), (bref, 'bleu')):
            rond(ctx, pos(ms), y, 9, c['fond'])
            rond(ctx, pos(ms), y, 7, c[teinte])


if __name__ == '__main__':
    image('titre', 880, 290, titre)
    image('vitesse', 880, 325, vitesse)

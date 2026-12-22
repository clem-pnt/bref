#!/usr/bin/env python3
"""Dessine les images du README (il faut pycairo et la police Fira)."""
import os
import cairo

ICI = os.path.dirname(os.path.abspath(__file__))
MODES = {
    'clair': dict(encre='#191919', gris='#666666', bleu='#257de0', barre='#b4b4b4'),
    'sombre': dict(encre='#efefef', gris='#9c9c9c', bleu='#338ced', barre='#5f6670'),
}
CODE = 'fFACT,NtilN,2tr1termNcFACTsN,1tefMAINtpcFACT,10te'
# millisecondes, de bench/bench.py : Bref, C, Python
TEMPS = {'Fibonacci': (28, 24, 1994), 'Nombres premiers': (173, 186, 978), 'Tri': (8.6, 9.9, 1116),
         'Matrices': (3.5, 3.1, 662), 'Collatz': (17, 17, 683)}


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
    gauche, longueur = 250, 530
    for k, (nom, temps) in enumerate(TEMPS.items()):
        haut = 12 + k * 86
        texte(ctx, 20, haut + 14, nom, 'Fira Sans Bold 17px', c['encre'])
        for j, (langage, ms) in enumerate(zip(('Bref', 'C', 'Python'), temps)):
            y = haut + j * 22
            teinte = c['encre'] if langage == 'Bref' else c['gris']
            police = 'Fira Sans Bold 15px' if langage == 'Bref' else 'Fira Sans 15px'
            texte(ctx, gauche - 12, y + 14, langage, police, teinte, 1)
            large = max(ms * longueur / 2000, 2)
            couleur(ctx, c['bleu' if langage == 'Bref' else 'barre'])
            ctx.rectangle(gauche, y + 2, large, 14)
            ctx.fill()
            texte(ctx, gauche + large + 8, y + 14, f'{ms} ms'.replace('.', ','), police, teinte)


if __name__ == '__main__':
    image('titre', 880, 290, titre)
    image('vitesse', 880, 435, vitesse)

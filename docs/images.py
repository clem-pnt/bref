#!/usr/bin/env python3
"""Dessine les images du README (il faut pycairo et la police Fira)."""
import json, os
import cairo

ICI = os.path.dirname(os.path.abspath(__file__))
MODES = {
    'clair': dict(encre='#191919', gris='#666666', bleu='#257de0', barre='#b4b4b4'),
    'sombre': dict(encre='#efefef', gris='#9c9c9c', bleu='#338ced', barre='#5f6670'),
}
CODE = 'fFACT,NtilN,2tr1termNcFACTsN,1tefMAINtpcFACT,10te'
# dans l'ordre du graphique ; Python, hors échelle, est cité dans le texte du README
LANGAGES = {'C': 'C', 'Rust': 'Rust', 'Bref': 'Bref', 'Bref --elf': 'Bref sans gcc',
            'Node': 'JavaScript (Node)', 'brefc': 'Bref compilé par brefc'}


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
    with open(os.path.join(ICI, '..', 'bench', 'resultats.json'), encoding='utf-8') as f:
        rapport = json.load(f)['rapport_au_c']
    barres = sorted(((rapport[v], nom) for v, nom in LANGAGES.items() if v in rapport), key=lambda b: round(b[0], 1))
    gauche, longueur = 230, 540
    for k, (fois, nom) in enumerate(barres):
        y = 10 + k * 38
        bref = nom.startswith('Bref')
        teinte, police = (c['encre'], 'Fira Sans Bold 17px') if bref else (c['gris'], 'Fira Sans 17px')
        texte(ctx, gauche - 14, y + 18, nom, police, teinte, 1)
        large = longueur * fois / barres[-1][0]
        couleur(ctx, c['bleu' if bref else 'barre'])
        ctx.rectangle(gauche, y + 2, large, 22)
        ctx.fill()
        texte(ctx, gauche + large + 10, y + 18, f'{fois:.1f} ×'.replace('.', ','), police, teinte)


if __name__ == '__main__':
    image('titre', 880, 290, titre)
    image('vitesse', 880, 245, vitesse)

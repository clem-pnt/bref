"""Assembleur et éditeur de liens minimaux : du texte de gen_asm à un exécutable ELF x86-64.

Ne connaît que les instructions que gen_asm produit, et refuse toutes les autres.
Les octets sont identiques à ceux de GNU as (vérifié par test.py et fuzz.py).
"""
import re, struct

BASE, PAGE, ENTETE = 0x400000, 0x1000, 64 + 3 * 56
NOMS = ['ax', 'cx', 'dx', 'bx', 'sp', 'bp', 'si', 'di']
REGS = {**{'r' + n: (k, 8) for k, n in enumerate(NOMS)}, **{'e' + n: (k, 4) for k, n in enumerate(NOMS)},
        **{f'r{k}': (k, 8) for k in range(8, 16)}, **{f'r{k}d': (k, 4) for k in range(8, 16)},
        **{n: (k, 1) for k, n in enumerate(['al', 'cl', 'dl', 'bl'])}}
ALU = {'add': 0, 'and': 4, 'sub': 5, 'xor': 6, 'cmp': 7}
UNAIRE = {'inc': (0xFF, 0), 'dec': (0xFF, 1), 'neg': (0xF7, 3), 'div': (0xF7, 6), 'idiv': (0xF7, 7)}
COND = {'b': 2, 'ae': 3, 'e': 4, 'z': 4, 'ne': 5, 'nz': 5, 'a': 7, 's': 8, 'ns': 9, 'l': 12, 'ge': 13, 'le': 14, 'g': 15}
SEULES = {'ret': b'\xC3', 'leave': b'\xC9', 'cdq': b'\x99', 'syscall': b'\x0F\x05'}
TAILLES = {'byte': 1, 'dword': 4}


# ---------------------------------------------------------------- opérandes
# ('reg', n, taille)   ('imm', valeur, symbole)   ('mem', taille, base, index, échelle, décalage, symbole)
def termes(txt):
    """'rax*4 + z_T - 8' -> registres [(n, échelle)], constante, symbole"""
    regs, const, sym = [], 0, None
    for t in txt.replace('-', '+-').replace(' ', '').split('+'):
        nom, _, echelle = t.partition('*')
        if nom in REGS:
            regs.append((REGS[nom][0], int(echelle or 0)))
        elif re.fullmatch(r'-?(0x)?[0-9a-f]+', t):
            const += int(t, 0)
        elif t:
            sym = t
    return regs, const, sym


def operande(txt):
    if txt in REGS:
        return ('reg', *REGS[txt])
    if txt.endswith(']'):
        debut, _, dedans = txt[:-1].partition('[')
        regs, const, sym = termes(dedans)
        index = next((r for r in regs if r[1]), regs[1] if len(regs) > 1 else None)
        base = next((r[0] for r in regs if r is not index), None)
        return ('mem', TAILLES.get(debut.split(' ')[0]), base, index and index[0],
                index and (index[1] or 1), const, sym)
    _, const, sym = termes(txt.removeprefix('offset '))
    return 'imm', const, sym


# ------------------------------------------------------------- instructions
def petit(v):
    return -128 <= v <= 127


def coder(op, reg, rm, taille, imm=None, imm8=False):
    """Préfixe REX, opcode, ModRM/SIB, immédiat. Rend (octets, [(position, symbole, ajout)])."""
    base = index = 0
    corps, fix = b'', []
    if rm[0] == 'reg':
        base = rm[1]
        corps = bytes([0xC0 | (reg & 7) << 3 | base & 7])
    else:
        _, _, b, x, echelle, dec, sym = rm
        base, index = b or 0, x or 0
        sib = (b is None or x is not None or b & 7 == 4)
        if b is None:
            mod, large = 0, 4
        elif sym or not petit(dec):
            mod, large = 2, 4
        elif dec or b & 7 == 5:
            mod, large = 1, 1
        else:
            mod, large = 0, 0
        corps = bytes([mod << 6 | (reg & 7) << 3 | (4 if sib else b & 7)])
        if sib:
            s = {1: 0, 2: 1, 4: 2, 8: 3}[echelle or 1]
            corps += bytes([s << 6 | (4 if x is None else x & 7) << 3 | (5 if b is None else b & 7)])
        if sym:
            fix.append((len(corps), sym, dec))
            dec = 0
        corps += dec.to_bytes(large, 'little', signed=True)
    rex = (taille == 8) << 3 | (reg > 7) << 2 | (index > 7) << 1 | (base > 7)
    tete = (bytes([0x40 | rex]) if rex else b'') + op
    if imm:
        corps, plus = ajoute_imm(corps, imm, 1 if imm8 or taille == 1 else 4)
        fix += plus
    return tete + corps, [(len(tete) + p, s, a) for p, s, a in fix]


def ajoute_imm(corps, imm, large):
    _, v, sym = imm
    if sym:
        return corps + bytes(4), [(len(corps), sym, v)]
    return corps + (v % (1 << 8 * large)).to_bytes(large, 'little'), []


def instruction(m, a):
    if m in SEULES and not a:
        return SEULES[m], []
    x, y = (a + [None, None])[:2]
    genres = ' '.join(o[0] for o in a)
    taille = next((o[2] for o in a if o[0] == 'reg'), x[1] if x[0] == 'mem' else None)
    larg = taille != 1                                  # bit « pas un octet » de l'opcode
    if m in ('push', 'pop') and genres == 'reg':
        return (b'\x41' if x[1] > 7 else b'') + bytes([(0x50 if m == 'push' else 0x58) + (x[1] & 7)]), []
    if m == 'push' and genres == 'imm':
        return ajoute_imm(b'\x6A' if petit(x[1]) else b'\x68', x, 1 if petit(x[1]) else 4)
    if m in UNAIRE and genres in ('reg', 'mem'):
        op, n = UNAIRE[m]
        return coder(bytes([op]), n, x, taille)
    if m[:3] == 'set' and genres in ('reg', 'mem'):
        return coder(bytes([0x0F, 0x90 + COND[m[3:]]]), 0, x, 1)
    if m[:4] == 'cmov' and genres in ('reg reg', 'reg mem'):
        return coder(bytes([0x0F, 0x40 + COND[m[4:]]]), x[1], y, taille)
    if m == 'lea' and genres == 'reg mem':
        return coder(b'\x8D', x[1], y, taille)
    if m == 'movzx' and genres in ('reg reg', 'reg mem') and (y[2] if y[0] == 'reg' else y[1]) == 1:
        return coder(b'\x0F\xB6', x[1], y, x[2])
    if m == 'movsxd' and genres == 'reg reg':
        return coder(b'\x63', x[1], y, 8)
    if m in ('sar', 'shl', 'shr') and genres == 'reg imm':
        n = {'shl': 4, 'shr': 5, 'sar': 7}[m]
        return coder(b'\xD1', n, x, taille) if y[1] == 1 else coder(b'\xC1', n, x, taille, y, True)
    if m == 'imul' and genres in ('reg reg imm', 'reg mem imm'):
        court = petit(a[2][1])
        return coder(b'\x6B' if court else b'\x69', x[1], y, taille, a[2], court)
    if m == 'test' and genres == 'reg imm' and taille == 4:
        return ajoute_imm(b'\xA9', y, 4) if x[1] == 0 else coder(b'\xF7', 0, x, taille, y)
    if m == 'test' and genres == 'reg reg':
        return coder(bytes([0x84 + larg]), y[1], x, taille)
    if genres in ('reg imm', 'mem imm') and taille:
        v = y[1]
        if taille == 4:                                 # 0x80000001 et -2147483647 : mêmes 32 bits
            v = (v + 2**31) % 2**32 - 2**31
        court = y[2] is None and petit(v)
        if m == 'mov' and x[0] == 'reg' and taille == 4:
            return ajoute_imm((b'\x41' if x[1] > 7 else b'') + bytes([0xB8 + (x[1] & 7)]), y, 4)
        if m == 'mov' and x[0] == 'mem':
            return coder(bytes([0xC6 + larg]), 0, x, taille, y)
        if m == 'imul' and x[0] == 'reg':
            return coder(b'\x6B' if court else b'\x69', x[1], x, taille, y, court)
        if m in ALU:
            n = ALU[m]
            if x[:2] == ('reg', 0) and (taille == 1 or not court):     # forme courte de eax / al
                tete = (b'\x48' if taille == 8 else b'') + bytes([n * 8 + 4 + larg])
                return ajoute_imm(tete, y, 4 if larg else 1)
            return coder(bytes([(0x83 if court else 0x81) if larg else 0x80]), n, x, taille, y, court)
    if genres in ('reg reg', 'mem reg', 'reg mem'):
        vers_reg = genres == 'reg mem'
        reg, rm = (x, y) if vers_reg else (y, x)
        if m == 'imul' and x[0] == 'reg':
            return coder(b'\x0F\xAF', x[1], y, taille)
        op = 0x88 if m == 'mov' else ALU[m] * 8 if m in ALU else None
        if op is not None:
            return coder(bytes([op + larg + 2 * vers_reg]), reg[1], rm, taille)
    raise ValueError(f"instruction non gérée : {m} {a}")


# --------------------------------------------------------------- assemblage
LIGNE = re.compile(r'\s*(?:(\w[\w]*|\.L\d+):)?\s*(?:([.\w]+)\s*(.*?))?\s*$')


def chaine(txt):
    return re.sub(rb'\\([0-7]{3}|n)', lambda m: b'\n' if m[1] == b'n' else bytes([int(m[1], 8)]),
                  txt[1:-1].encode('ascii'))


def assembler(texte, bss=None):
    """Rend (code, constantes, taille des zéros, adresses des symboles)."""
    items, rodata, zeros, section = [], bytearray(), 0, 'text'
    symboles, numeros = {}, {}          # nom -> (section, position) ; '1' -> nombre de définitions
    for ligne in texte.split('\n'):
        nom, m, reste = LIGNE.match(ligne.split('#')[0]).groups()
        if nom:
            if nom.isdigit():
                numeros[nom] = numeros.get(nom, 0) + 1
                nom = f"{nom}@{numeros[nom]}"
            if nom in symboles:
                raise ValueError(f"symbole en double : {nom}")
            symboles[nom] = section, {'text': len(items), 'rodata': len(rodata), 'bss': zeros}[section]
        if not m:
            continue
        if m in ('.text', '.bss'):
            section = m[1:]
        elif m == '.section':
            section = reste.split(',')[0][1:]
        elif m == '.skip':
            zeros += int(reste)
        elif m == '.balign':
            zeros += -zeros % int(reste)
        elif m in ('.ascii', '.asciz'):
            rodata += chaine(reste) + b'\0' * (m == '.asciz')
        elif m[0] == '.':
            if m not in ('.intel_syntax', '.globl'):
                raise ValueError(f"directive non gérée : {m}")
        elif m == 'call' or m[0] == 'j':
            if re.fullmatch(r'\d+[bf]', reste):         # 1b : le précédent, 1f : le suivant
                reste = f"{reste[:-1]}@{numeros.get(reste[:-1], 0) + (reste[-1] == 'f')}"
            # [court ?, opcode court, opcode long, cible]
            items.append([False, b'', b'\xE8', reste] if m == 'call' else
                         [True, b'\xEB', b'\xE9', reste] if m == 'jmp' else
                         [True, bytes([0x70 + COND[m[1:]]]), bytes([0x0F, 0x80 + COND[m[1:]]]), reste])
        else:
            items.append(instruction(m, [operande(o.strip()) for o in reste.split(',')] if reste else []))
    # Sauts : tous courts au départ, on allonge ceux qui n'atteignent pas leur cible.
    while True:
        pos = [0]
        for it in items:
            pos.append(pos[-1] + (len(it[0]) if type(it) is tuple else 2 if it[0] else len(it[2]) + 4))
        loin = [it for k, it in enumerate(items) if type(it) is list and it[0]
                and not petit(pos[symboles[it[3]][1]] - pos[k + 1])]
        if not loin:
            break
        for it in loin:
            it[0] = False
    debut = {'text': BASE + ENTETE, 'rodata': BASE + ENTETE + pos[-1]}
    debut['bss'] = bss or -(-(debut['rodata'] + len(rodata)) // PAGE) * PAGE
    adresse = {n: debut[s] + (pos[p] if s == 'text' else p) for n, (s, p) in symboles.items()}
    code = bytearray()
    for k, it in enumerate(items):
        if type(it) is tuple:
            octets = bytearray(it[0])
            for p, sym, ajout in it[1]:
                octets[p:p + 4] = struct.pack('<i', adresse[sym] + ajout)
            code += octets
        else:
            ecart = adresse[it[3]] - debut['text'] - pos[k + 1]
            code += it[1] + struct.pack('<b', ecart) if it[0] else it[2] + struct.pack('<i', ecart)
    return bytes(code), bytes(rodata), zeros, adresse, debut


def generer(texte):
    code, rodata, zeros, adresse, debut = assembler(texte)
    fichier = ENTETE + len(code) + len(rodata)
    segment = lambda genre, droits, adr, dans_fichier, en_memoire, alig: struct.pack(
        '<IIQQQQQQ', genre, droits, 0, adr, adr, dans_fichier, en_memoire, alig)
    return b''.join([
        b'\x7fELF\2\1\1' + bytes(9),
        struct.pack('<HHIQQQIHHHHHH', 2, 62, 1, adresse['_start'], 64, 0, 0, 64, 56, 3, 0, 0, 0),
        segment(1, 5, BASE, fichier, fichier, PAGE),            # code et constantes : lecture + exécution
        segment(1, 6, debut['bss'], 0, zeros, PAGE),            # variables : lecture + écriture
        segment(0x6474E551, 6, 0, 0, 0, 16),                    # pile non exécutable
        code, rodata])

#!/usr/bin/env python3
"""Recopie dans brefc.brf le support d'exécution de gen_asm (code machine), puis produit ./brefc.

brefc se compile ensuite lui-même ; on vérifie que le résultat est stable, à l'octet près.
"""
import os, struct, subprocess, sys, tempfile
import gen_asm, gen_elf, bref

ICI = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ICI, 'brefc.brf')
ZERO = 0x10000000
NOMS = ['debut', 'fin', 'ecrire', 'octet', 'texte', 'car', 'lire', 'indice', 'hasard', 'semer']


def support():
    code, rodata, zeros, adresse, _ = gen_elf.assembler('.text\n' + gen_asm.RUNTIME, ZERO)
    blob = code + rodata
    blob += bytes(-len(blob) % 4)
    mots = struct.unpack(f'<{len(blob) // 4}i', blob)
    appels = [f"c OM, {'u ' * (m < 0)}{abs(m) if m != -2**31 else 0} t" for m in mots]
    assert -2**31 not in mots, "ce mot ne s'écrit pas comme un littéral"
    return '\n'.join([*(f"k R{n.upper()}, {adresse['rt_' + n]} t" for n in NOMS),
                      f"f BLOB t                             # support d'exécution : {len(blob)} octets",
                      *('  ' + '  '.join(appels[k:k + 6]) for k in range(0, len(appels), 6)), 'e', '']), -(-zeros // 64) * 64


def integrer():
    with open(SOURCE, encoding='utf-8') as f:
        src = f.read()
    avant, reste = src.split('# >>> support (écrit par amorce.py)\n')
    apres = reste.split('# <<< support')[1]
    bloc, zeros = support()
    lignes = [f"v gZERO, {ZERO + zeros} t                      # première adresse libre, après les variables du support (écrit par amorce.py)"
              if x.startswith('v gZERO,') else x for x in avant.split('\n')]
    neuf = '\n'.join(lignes) + '# >>> support (écrit par amorce.py)\n' + bloc + '# <<< support' + apres
    if neuf != src:
        with open(SOURCE, 'w', encoding='utf-8') as f:
            f.write(neuf)
    return neuf


def compiler(brefc, src):
    """Compile src avec l'exécutable brefc. Rend (code, octets produits)."""
    r = subprocess.run([brefc], input=src.encode('utf-8'), capture_output=True, timeout=20)
    return r.returncode, r.stdout


def ecrire(chemin, octets):
    if os.path.isfile(chemin):
        os.unlink(chemin)
    with open(chemin, 'wb') as f:
        f.write(octets)
    os.chmod(chemin, 0o755)


def amorcer(sortie):
    src = integrer()
    with tempfile.TemporaryDirectory() as d:
        etapes = [os.path.join(d, f'brefc{k}') for k in range(3)]
        bref.compiler_elf(bref.assembler(src), etapes[0])       # 0 : compilé par bref.py
        for avant, apres in zip(etapes, etapes[1:]):        # 1 : par 0 ; 2 : par 1
            code, octets = compiler(avant, src)
            if code:
                sys.exit(f"brefc.brf:{octets.decode('utf-8', 'replace') if code == 1 else code}")
            ecrire(apres, octets)
        with open(etapes[1], 'rb') as a, open(etapes[2], 'rb') as b:
            octets = a.read()
            if octets != b.read():
                sys.exit("brefc compilé par lui-même donne un autre exécutable")
    ecrire(sortie, octets)
    return len(octets)


if __name__ == '__main__':
    print(f"./brefc : {amorcer('brefc')} octets, identique quand il se recompile lui-même")

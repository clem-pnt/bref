N = 12
col, da, db = [0] * N, [0] * (2 * N), [0] * (2 * N)

def poser(l):
    if l == N:
        return 1
    nb = 0
    for c in range(N):
        if not (col[c] or da[l + c] or db[l - c + N]):
            col[c] = da[l + c] = db[l - c + N] = 1
            nb += poser(l + 1)
            col[c] = da[l + c] = db[l - c + N] = 0
    return nb

print(poser(0))

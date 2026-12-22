N = 6000

def distance(a, b):
    ligne = list(range(N + 1))
    for i in range(N):
        diag = ligne[0]
        ligne[0] = i + 1
        for j in range(N):
            haut = ligne[j + 1]
            ligne[j + 1] = min(min(haut, ligne[j]) + 1, diag + (a[i] != b[j]))
            diag = haut
    return ligne[N]

def main():
    a, b, x = [], [], 1
    for i in range(N):
        x = (x * 75 + 74) % 65537
        a.append(x % 4)
        x = (x * 75 + 74) % 65537
        b.append(x % 4)
    print(distance(a, b))

main()

def main():
    MAX = 5000000
    barre = [0] * MAX
    nb = 0
    i = 2
    while i < MAX:
        if not barre[i]:
            nb += 1
            for j in range(i + i, MAX, i):
                barre[j] = 1
        i += 1
    print(nb)

main()

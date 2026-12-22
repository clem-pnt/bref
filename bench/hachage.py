def main():
    CASES = 2097152
    table = [0] * CASES
    x, essais, nb = 1, 0, 0
    for i in range(3000000):
        x = (x * 1103 + 12345) % 1000003
        h = x * 31 % CASES
        while table[h] and table[h] != x + 1:
            h = (h + 1) % CASES
            essais += 1
        if not table[h]:
            table[h] = x + 1
            nb += 1
    print(nb, essais, sep='\n')

main()

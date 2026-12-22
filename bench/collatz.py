def main():
    max = qui = 0
    for i in range(1, 100000):
        n = i
        l = 1
        while n != 1:
            if n % 2:
                n = 3 * n + 1
            else:
                n = n // 2
            l += 1
        if l > max:
            max = l
            qui = i
    print(qui, max, sep='\n')

main()

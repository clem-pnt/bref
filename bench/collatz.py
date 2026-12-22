def main():
    total = 0
    for tour in range(10):
        for i in range(1, 100000):
            n = i + tour
            while n != 1:
                if n % 2:
                    n = 3 * n + 1
                else:
                    n = n // 2
                total += 1
    print(total)

main()

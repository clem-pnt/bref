def main():
    N = 200
    a = [i % 7 for i in range(N * N)]
    b = [i % 11 for i in range(N * N)]
    c = [0] * (N * N)
    for i in range(N):
        for j in range(N):
            s = 0
            for k in range(N):
                s += a[i * N + k] * b[k * N + j]
            c[i * N + j] = s
    print(sum(c))

main()

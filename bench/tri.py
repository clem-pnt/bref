def main():
    N = 8000
    t = []
    x = 1
    for i in range(N):
        x = (x * 75 + 74) % 65537
        t.append(x)
    for i in range(1, N):
        x = t[i]
        j = i
        while j > 0 and t[j - 1] > x:
            t[j] = t[j - 1]
            j -= 1
        t[j] = x
    print(t[0], t[4000], t[7999], sep='\n')

main()

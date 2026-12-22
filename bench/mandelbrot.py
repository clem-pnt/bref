L, H, UN = 600, 400, 4096   # virgule fixe

def point(a, b):
    x = y = n = 0
    while n < 200 and x * x + y * y < 4 * UN * UN:
        z = int((x * x - y * y) / UN) + a
        y = int(2 * x * y / UN) + b
        x = z
        n += 1
    return n

def main():
    s = 0
    for j in range(H):
        for i in range(L):
            s += point(i * (3 * UN) // L - 2 * UN, j * (2 * UN) // H - UN)
    print(s)

main()

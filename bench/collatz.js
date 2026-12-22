let total = 0;
for (let tour = 0; tour < 10; tour++)
    for (let i = 1; i < 100000; i++) {
        let n = i + tour;
        while (n !== 1) {
            if (n % 2) n = 3 * n + 1;
            else n = n / 2;
            total++;
        }
    }
console.log(total);

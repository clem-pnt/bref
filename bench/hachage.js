const CASES = 2097152;
const table = new Int32Array(CASES);
let x = 1, essais = 0, nb = 0;
for (let i = 0; i < 3000000; i++) {
    x = (x * 1103 + 12345) % 1000003;
    let h = x * 31 % CASES;
    while (table[h] && table[h] !== x + 1) {
        h = (h + 1) % CASES;
        essais++;
    }
    if (!table[h]) {
        table[h] = x + 1;
        nb++;
    }
}
console.log(`${nb}\n${essais}`);

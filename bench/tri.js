const N = 36000;
const t = new Int32Array(N);
let x = 1;
for (let i = 0; i < N; i++) {
    x = (x * 75 + 74) % 65537;
    t[i] = x;
}
for (let i = 1; i < N; i++) {
    let j = i;
    x = t[i];
    while (j > 0 && t[j - 1] > x) {
        t[j] = t[j - 1];
        j--;
    }
    t[j] = x;
}
console.log(`${t[0]}\n${t[18000]}\n${t[35999]}`);

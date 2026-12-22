const N = 6000;
const a = new Int32Array(N), b = new Int32Array(N), ligne = new Int32Array(N + 1);
function min(x, y) { return x < y ? x : y; }
function distance(a, b) {
    for (let j = 0; j <= N; j++) ligne[j] = j;
    for (let i = 0; i < N; i++) {
        let diag = ligne[0];
        ligne[0] = i + 1;
        for (let j = 0; j < N; j++) {
            const haut = ligne[j + 1];
            ligne[j + 1] = min(min(haut, ligne[j]) + 1, diag + (a[i] !== b[j] ? 1 : 0));
            diag = haut;
        }
    }
    return ligne[N];
}
let x = 1;
for (let i = 0; i < N; i++) {
    x = (x * 75 + 74) % 65537;
    a[i] = x % 4;
    x = (x * 75 + 74) % 65537;
    b[i] = x % 4;
}
console.log(distance(a, b));

const N = 600;
const a = new Int32Array(N * N), b = new Int32Array(N * N), c = new Int32Array(N * N);
for (let i = 0; i < N * N; i++) {
    a[i] = i % 7;
    b[i] = i % 11;
}
let s = 0;
for (let i = 0; i < N; i++)
    for (let j = 0; j < N; j++) {
        s = 0;
        for (let k = 0; k < N; k++) s += a[i * N + k] * b[k * N + j];
        c[i * N + j] = s;
    }
s = 0;
for (let i = 0; i < N * N; i++) s = (s + c[i]) % 1000003;
console.log(s);

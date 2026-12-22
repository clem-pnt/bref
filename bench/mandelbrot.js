const L = 600, H = 400, UN = 4096;   // virgule fixe
function point(a, b) {
    let x = 0, y = 0, n = 0;
    while (n < 200 && x * x + y * y < 4 * UN * UN) {
        const z = ((x * x - y * y) / UN | 0) + a;
        y = (2 * x * y / UN | 0) + b;
        x = z;
        n++;
    }
    return n;
}
let s = 0;
for (let j = 0; j < H; j++)
    for (let i = 0; i < L; i++) s += point((i * (3 * UN) / L | 0) - 2 * UN, (j * (2 * UN) / H | 0) - UN);
console.log(s);

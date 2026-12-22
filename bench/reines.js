const N = 12;
const col = new Int32Array(N), da = new Int32Array(2 * N), db = new Int32Array(2 * N);
function poser(l) {
    if (l === N) return 1;
    let nb = 0;
    for (let c = 0; c < N; c++)
        if (!(col[c] || da[l + c] || db[l - c + N])) {
            col[c] = da[l + c] = db[l - c + N] = 1;
            nb += poser(l + 1);
            col[c] = da[l + c] = db[l - c + N] = 0;
        }
    return nb;
}
console.log(poser(0));

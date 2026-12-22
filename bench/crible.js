const MAX = 5000000;
const barre = new Int32Array(MAX);
let nb = 0;
for (let i = 2; i < MAX; i++)
    if (!barre[i]) {
        nb++;
        for (let j = i + i; j < MAX; j += i) barre[j] = 1;
    }
console.log(nb);

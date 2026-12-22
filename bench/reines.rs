const N: usize = 12;
struct Plateau { col: [i32; N], da: [i32; 2 * N], db: [i32; 2 * N] }
fn poser(p: &mut Plateau, l: usize) -> i32 {
    if l == N { return 1 }
    let mut nb = 0;
    for c in 0..N {
        if p.col[c] == 0 && p.da[l + c] == 0 && p.db[l + N - c] == 0 {
            p.col[c] = 1; p.da[l + c] = 1; p.db[l + N - c] = 1;
            nb += poser(p, l + 1);
            p.col[c] = 0; p.da[l + c] = 0; p.db[l + N - c] = 0;
        }
    }
    nb
}
fn main() {
    let mut p = Plateau { col: [0; N], da: [0; 2 * N], db: [0; 2 * N] };
    println!("{}", poser(&mut p, 0));
}

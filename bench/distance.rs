const N: usize = 6000;
fn distance(a: &[i32], b: &[i32]) -> i32 {
    let mut ligne: Vec<i32> = (0..=N as i32).collect();
    for i in 0..N {
        let mut diag = ligne[0];
        ligne[0] = i as i32 + 1;
        for j in 0..N {
            let haut = ligne[j + 1];
            ligne[j + 1] = (haut.min(ligne[j]) + 1).min(diag + (a[i] != b[j]) as i32);
            diag = haut;
        }
    }
    ligne[N]
}
fn main() {
    let (mut a, mut b, mut x) = (vec![0; N], vec![0; N], 1);
    for i in 0..N {
        x = (x * 75 + 74) % 65537;
        a[i] = x % 4;
        x = (x * 75 + 74) % 65537;
        b[i] = x % 4;
    }
    println!("{}", distance(&a, &b));
}

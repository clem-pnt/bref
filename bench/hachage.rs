const CASES: usize = 2097152;
fn main() {
    let mut table = vec![0i32; CASES];
    let (mut x, mut essais, mut nb) = (1i32, 0, 0);
    for _ in 0..3000000 {
        x = (x * 1103 + 12345) % 1000003;
        let mut h = (x * 31) as usize % CASES;
        while table[h] != 0 && table[h] != x + 1 {
            h = (h + 1) % CASES;
            essais += 1;
        }
        if table[h] == 0 {
            table[h] = x + 1;
            nb += 1;
        }
    }
    println!("{nb}\n{essais}");
}

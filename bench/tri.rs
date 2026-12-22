const N: usize = 36000;
fn main() {
    let mut t = vec![0i32; N];
    let mut x = 1;
    for i in 0..N {
        x = (x * 75 + 74) % 65537;
        t[i] = x;
    }
    for i in 1..N {
        let mut j = i;
        x = t[i];
        while j > 0 && t[j - 1] > x {
            t[j] = t[j - 1];
            j -= 1;
        }
        t[j] = x;
    }
    println!("{}\n{}\n{}", t[0], t[18000], t[35999]);
}

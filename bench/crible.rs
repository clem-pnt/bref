const MAX: usize = 5000000;
fn main() {
    let mut barre = vec![0i32; MAX];
    let mut nb = 0;
    for i in 2..MAX {
        if barre[i] == 0 {
            nb += 1;
            let mut j = i + i;
            while j < MAX {
                barre[j] = 1;
                j += i;
            }
        }
    }
    println!("{nb}");
}

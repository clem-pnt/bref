fn main() {
    let mut total = 0i32;
    for tour in 0..10 {
        for i in 1..100000 {
            let mut n: i32 = i + tour;
            while n != 1 {
                if n % 2 != 0 { n = 3 * n + 1 } else { n = n / 2 }
                total += 1;
            }
        }
    }
    println!("{total}");
}

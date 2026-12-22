const L: i32 = 600;
const H: i32 = 400;
const UN: i32 = 4096; // virgule fixe
fn point(a: i32, b: i32) -> i32 {
    let (mut x, mut y, mut n) = (0, 0, 0);
    while n < 200 && x * x + y * y < 4 * UN * UN {
        let z = (x * x - y * y) / UN + a;
        y = 2 * x * y / UN + b;
        x = z;
        n += 1;
    }
    n
}
fn main() {
    let mut s = 0;
    for j in 0..H {
        for i in 0..L {
            s += point(i * (3 * UN) / L - 2 * UN, j * (2 * UN) / H - UN);
        }
    }
    println!("{s}");
}

const N: usize = 600;
fn main() {
    let mut a = vec![0i32; N * N];
    let mut b = vec![0i32; N * N];
    let mut c = vec![0i32; N * N];
    for i in 0..N * N {
        a[i] = i as i32 % 7;
        b[i] = i as i32 % 11;
    }
    for i in 0..N {
        for j in 0..N {
            let mut s = 0;
            for k in 0..N {
                s += a[i * N + k] * b[k * N + j];
            }
            c[i * N + j] = s;
        }
    }
    let mut s = 0;
    for i in 0..N * N {
        s = (s + c[i]) % 1000003;
    }
    println!("{s}");
}

fn duplicar(v: &mut [i32]) {
    for x in v.iter_mut() {
        *x *= 2;
    }
}

fn main() {
    let v = vec![1, 2, 3]; // sin mut
    duplicar(&mut v);
    println!("{:?}", v);
}

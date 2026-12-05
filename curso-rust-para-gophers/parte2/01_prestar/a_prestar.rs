fn total(v: &[i32]) -> i32 { // & : prestado para leer
    v.iter().sum()
}

fn duplicar(v: &mut [i32]) { // &mut : prestado para escribir
    for x in v.iter_mut() {
        *x *= 2;
    }
}

fn agregar(v: &mut Vec<i32>, x: i32) {
    v.push(x);
}

fn main() {
    let mut v = vec![1, 2, 3];
    duplicar(&mut v);
    agregar(&mut v, 10);
    println!("{:?} total: {}", v, total(&v));
}

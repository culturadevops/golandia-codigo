fn main() {
    let mut v = vec![1, 0, 0];
    let p = &mut v[0]; // una referencia al primer elemento
    v.push(4); // push puede mover el vector a otra parte de la memoria
    *p = 100;
    println!("v[0] = {}", v[0]);
}

fn main() {
    let mut v = vec![1, 0, 0];
    let a = &v; // muchas referencias de lectura: sin problema
    let b = &v;
    println!("{} {}", a[0], b[0]);
    // a y b ya no se usan más abajo: el préstamo terminó aquí
    let p = &mut v[0];
    *p = 100;
    v.push(4);
    println!("{:?}", v);
}

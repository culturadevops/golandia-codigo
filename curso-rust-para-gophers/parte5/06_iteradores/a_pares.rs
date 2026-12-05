fn main() {
    let v = vec![1, 2, 3, 4, 5, 6];
    // Iterator: una cadena de adaptadores, perezosa, que el compilador junta en un solo bucle.
    let suma: i32 = v.iter().filter(|x| *x % 2 == 0).map(|x| x * x).sum();
    println!("suma de cuadrados de pares: {suma}");
    let pares: Vec<i32> = v.iter().copied().filter(|x| x % 2 == 0).collect();
    println!("{:?}", pares);
}

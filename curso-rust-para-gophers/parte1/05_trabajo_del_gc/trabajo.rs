fn main() {
    let mut total = 0;
    for ronda in 1..=50 {
        let mut palabras: Vec<String> = Vec::with_capacity(200_000);
        for i in 0..200_000 {
            palabras.push((i * ronda).to_string());
        }
        for p in &palabras {
            total += p.len();
        }
    } // palabras sale de su bloque: sus 200.000 textos se liberan aquí, en cada ronda
    println!("bytes de texto: {total}");
}

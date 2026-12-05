// Linea<'a> no puede vivir más que el texto del que salen metodo y ruta: no copia nada.
struct Linea<'a> {
    metodo: &'a str,
    ruta: &'a str,
}

fn leer(texto: &str) -> Vec<Linea<'_>> {
    texto
        .lines()
        .map(|l| {
            let (metodo, ruta) = l.split_once(' ').unwrap_or((l, ""));
            Linea { metodo, ruta }
        })
        .collect()
}

fn main() {
    let log = String::from("GET /\nPOST /api/productos\nGET /up");
    let lineas = leer(&log);
    for l in &lineas {
        println!("{:<4} {}", l.metodo, l.ruta);
    }
    drop(log); // ¿y si suelto el texto mientras las líneas siguen vivas?
    println!("{}", lineas.len());
}

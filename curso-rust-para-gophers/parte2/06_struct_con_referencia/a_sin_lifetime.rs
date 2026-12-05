struct Linea {
    metodo: &str,
    ruta: &str,
}

fn main() {
    let l = Linea { metodo: "GET", ruta: "/" };
    println!("{} {}", l.metodo, l.ruta);
}

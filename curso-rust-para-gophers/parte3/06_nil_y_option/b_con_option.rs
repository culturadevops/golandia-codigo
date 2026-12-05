struct Config {
    puerto: u16,
}

fn buscar(nombre: &str) -> Option<Config> {
    if nombre == "api" { Some(Config { puerto: 8080 }) } else { None }
}

fn puerto_de(nombre: &str) -> Option<u16> {
    let c = buscar(nombre)?; // ? también sirve con Option: si es None, devuelve None
    Some(c.puerto)
}

fn main() {
    for nombre in ["api", "web"] {
        match buscar(nombre) {
            Some(c) => println!("{nombre}: {}", c.puerto),
            None => println!("{nombre}: no existe"),
        }
    }
    println!("{:?} {:?}", puerto_de("api"), puerto_de("web"));
    println!("web: {}", puerto_de("web").unwrap_or(80));
}

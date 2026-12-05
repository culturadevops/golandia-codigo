use std::collections::HashMap;

struct Config {
    puerto: u16,
}

fn buscar(nombre: &str) -> Option<Config> {
    if nombre == "api" { Some(Config { puerto: 8080 }) } else { None }
}

fn main() {
    let anios = HashMap::from([("go", 2009), ("rust", 2015)]);
    println!("zig: {:?}", anios.get("zig")); // Option: Some(valor) o None
    if anios.get("zig").is_none() {
        println!("zig no está");
    }
    println!("api: {}", buscar("api").puerto);
}

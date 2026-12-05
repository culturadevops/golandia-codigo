// Un programa de Rust normal, con main y println, compilado para WASI (wasm32-wasip1).
use std::fs;

fn main() {
    println!("hola desde Rust, dentro de Go");
    let args: Vec<String> = std::env::args().collect();
    println!("argumentos: {:?}", args);
    for ruta in ["/etc/hostname", "/datos/saludo.txt"] {
        match fs::read_to_string(ruta) {
            Ok(t) => println!("{ruta}: {}", t.trim()),
            Err(e) => println!("{ruta}: {e}"),
        }
    }
}

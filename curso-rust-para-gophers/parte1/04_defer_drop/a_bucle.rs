use std::fs::{self, File};

fn abiertos() -> usize {
    fs::read_dir("/proc/self/fd").unwrap().count()
}

fn main() {
    println!("al empezar: {} archivos abiertos", abiertos());
    for i in 1..=3 {
        let _f = File::open("/etc/hostname").unwrap();
        println!("vuelta {i}: {} archivos abiertos", abiertos());
    } // _f se cierra aquí, al final de CADA vuelta: no hay defer
}

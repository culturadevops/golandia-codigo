struct Config {
    puerto: u16,
}

fn nueva() -> &Config {
    let c = Config { puerto: 8080 };
    &c
}

fn main() {
    let c = nueva();
    println!("puerto {}", c.puerto);
}

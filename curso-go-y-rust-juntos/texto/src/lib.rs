//! texto: una biblioteca pequeña de Rust para llamarla desde Go, por cgo (C) y por WebAssembly.
//! Todas las funciones exportadas usan la convención de llamada de C: extern "C" y #[unsafe(no_mangle)].
use std::ffi::{CStr, CString, c_char};
use std::slice;

/// Suma dos enteros. Lo más simple que se puede llamar desde fuera: sirve para medir lo que cuesta cruzar.
#[unsafe(no_mangle)]
pub extern "C" fn texto_sumar(a: i64, b: i64) -> i64 {
    a.wrapping_add(b)
}

/// Cuenta las palabras de un texto que llega como puntero y largo: no se copia nada.
///
/// # Safety
/// `ptr` tiene que apuntar a `len` bytes válidos mientras dura la llamada.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_contar_palabras(ptr: *const u8, len: usize) -> u64 {
    let bytes = unsafe { slice::from_raw_parts(ptr, len) };
    String::from_utf8_lossy(bytes).split_whitespace().count() as u64
}

/// FNV-1a de 64 bits de un búfer: trabajo de verdad, para comparar con el mismo cálculo en Go.
///
/// # Safety
/// `ptr` tiene que apuntar a `len` bytes válidos mientras dura la llamada.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_fnv(ptr: *const u8, len: usize) -> u64 {
    let bytes = unsafe { slice::from_raw_parts(ptr, len) };
    fnv(bytes)
}

pub fn fnv(bytes: &[u8]) -> u64 {
    let mut h: u64 = 0xcbf29ce484222325;
    for &b in bytes {
        h ^= b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    h
}

/// Convierte un texto en un «slug»: minúsculas, letras y números, y guiones entre palabras.
pub fn slug(s: &str) -> String {
    let mut out = String::new();
    for palabra in s.split(|c: char| !c.is_alphanumeric()).filter(|p| !p.is_empty()) {
        if !out.is_empty() {
            out.push('-');
        }
        out.extend(palabra.chars().flat_map(|c| c.to_lowercase()));
    }
    out
}

/// Devuelve el slug de un texto de C. La memoria del resultado es de Rust: quien llama tiene que
/// devolverla con texto_liberar, y con nada más.
///
/// # Safety
/// `s` tiene que ser un texto de C válido, terminado en cero.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_slug(s: *const c_char) -> *mut c_char {
    let entrada = unsafe { CStr::from_ptr(s) }.to_string_lossy();
    CString::new(slug(&entrada)).unwrap().into_raw()
}

/// Devuelve a Rust la memoria de un texto que salió de texto_slug.
///
/// # Safety
/// `s` tiene que venir de texto_slug, y no se puede liberar dos veces.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_liberar(s: *mut c_char) {
    if !s.is_null() {
        drop(unsafe { CString::from_raw(s) });
    }
}

/// Divide. Si b es cero, Rust entra en pánico... y un pánico no puede cruzar a C: el proceso entero aborta.
#[unsafe(no_mangle)]
pub extern "C" fn texto_dividir(a: i64, b: i64) -> i64 {
    a / b
}

/// La misma división, pero el pánico se atrapa con catch_unwind y se devuelve un código: 0 bien, -1 mal.
///
/// # Safety
/// `resultado` tiene que apuntar a un i64 válido.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_dividir_seguro(a: i64, b: i64, resultado: *mut i64) -> i32 {
    match std::panic::catch_unwind(|| a / b) {
        Ok(v) => {
            unsafe { *resultado = v };
            0
        }
        Err(_) => -1,
    }
}

/// Duerme `ms` milisegundos: una llamada larga, para ver qué hace el runtime de Go mientras espera a C.
#[cfg(not(target_arch = "wasm32"))]
#[unsafe(no_mangle)]
pub extern "C" fn texto_dormir(ms: u64) {
    std::thread::sleep(std::time::Duration::from_millis(ms));
}

// ── Solo para WebAssembly: la memoria del módulo es un arreglo de bytes, y Go necesita pedir un trozo
// ── para escribir ahí el texto de entrada, y devolverlo después.

/// Reserva `len` bytes dentro de la memoria del módulo y devuelve dónde empiezan.
#[cfg(target_arch = "wasm32")]
#[unsafe(no_mangle)]
pub extern "C" fn texto_reservar(len: usize) -> *mut u8 {
    let mut v = Vec::<u8>::with_capacity(len);
    let p = v.as_mut_ptr();
    std::mem::forget(v);
    p
}

/// Devuelve un trozo que salió de texto_reservar.
///
/// # Safety
/// `p` y `len` tienen que venir de la misma llamada a texto_reservar.
#[cfg(target_arch = "wasm32")]
#[unsafe(no_mangle)]
pub unsafe extern "C" fn texto_devolver(p: *mut u8, len: usize) {
    drop(unsafe { Vec::from_raw_parts(p, 0, len) });
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn slugs() {
        assert_eq!(slug("¡Hola, Golandia!"), "hola-golandia");
        assert_eq!(slug("  Go y Rust  juntos "), "go-y-rust-juntos");
    }
}

// Package cupones guarda la regla «secreta» de los cupones de descuento.
// Es un programa de DEMOSTRACIÓN para el banco del vídeo: nada aquí es real.
package cupones

// Valido dice si un código de cupón cumple la regla de la tienda:
// empieza por "GOL", mide 8 caracteres y sus cinco dígitos suman 17.
func Valido(codigo string) bool {
	if len(codigo) != 8 || codigo[:3] != "GOL" {
		return false
	}
	suma := 0
	for _, c := range codigo[3:] {
		if c < '0' || c > '9' {
			return false
		}
		suma += int(c - '0')
	}
	return suma == 17
}

// Descuento devuelve el total con un 15 % menos si el cupón es válido.
func Descuento(total int, codigo string) int {
	if Valido(codigo) {
		return total * 85 / 100
	}
	return total
}

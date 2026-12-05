package numeros

// Promedio devuelve el promedio de v, y false si v está vacío.
func Promedio(v []float64) (float64, bool) {
	if len(v) == 0 {
		return 0, false
	}
	suma := 0.0
	for _, x := range v {
		suma += x
	}
	return suma / float64(len(v)), true
}

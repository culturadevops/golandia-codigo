package main

import (
	"fmt"
	"runtime"
	"strconv"
)

func main() {
	total := 0
	for ronda := 1; ronda <= 50; ronda++ {
		palabras := make([]string, 0, 200_000)
		for i := 0; i < 200_000; i++ {
			palabras = append(palabras, strconv.Itoa(i*ronda))
		}
		for _, p := range palabras {
			total += len(p)
		}
	} // cada ronda deja 200.000 textos de basura: los recoge el recolector
	var m runtime.MemStats
	runtime.ReadMemStats(&m)
	fmt.Println("bytes de texto:", total)
	fmt.Println("ciclos del recolector:", m.NumGC)
}

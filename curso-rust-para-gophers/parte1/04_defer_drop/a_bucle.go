package main

import (
	"fmt"
	"os"
)

func abiertos() int {
	fds, _ := os.ReadDir("/proc/self/fd")
	return len(fds)
}

func main() {
	fmt.Println("al empezar:", abiertos(), "archivos abiertos")
	for i := 1; i <= 3; i++ {
		f, err := os.Open("/etc/hostname")
		if err != nil {
			panic(err)
		}
		defer f.Close() // se cierra al salir de main, no de la vuelta
		fmt.Printf("vuelta %d: %d archivos abiertos\n", i, abiertos())
	}
}

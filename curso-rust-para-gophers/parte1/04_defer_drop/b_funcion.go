package main

import (
	"fmt"
	"os"
)

func abiertos() int {
	fds, _ := os.ReadDir("/proc/self/fd")
	return len(fds)
}

// El arreglo de siempre en Go: una función por vuelta, para que el defer corra en cada una.
func leer(i int) {
	f, err := os.Open("/etc/hostname")
	if err != nil {
		panic(err)
	}
	defer f.Close()
	fmt.Printf("vuelta %d: %d archivos abiertos\n", i, abiertos())
}

func main() {
	fmt.Println("al empezar:", abiertos(), "archivos abiertos")
	for i := 1; i <= 3; i++ {
		leer(i)
	}
}

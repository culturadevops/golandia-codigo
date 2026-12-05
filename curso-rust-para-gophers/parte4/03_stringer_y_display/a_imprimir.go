package main

import "fmt"

type Version struct{ Mayor, Menor int }

func (v Version) String() string { return fmt.Sprintf("v%d.%d", v.Mayor, v.Menor) }

type Punto struct{ X, Y int } // sin String()

func main() {
	fmt.Println(Version{1, 27})  // fmt busca String() solo
	fmt.Println(Punto{3, 4})     // sin String(): imprime los campos
	fmt.Printf("%+v\n", Punto{3, 4})
}

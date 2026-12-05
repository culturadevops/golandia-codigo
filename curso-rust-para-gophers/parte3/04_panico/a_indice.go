package main

import (
	"fmt"
	"os"
)

func main() {
	v := []int{1, 2, 3}
	i := len(os.Args) + 4 // 5, pero el compilador no lo sabe
	fmt.Println(v[i])
}

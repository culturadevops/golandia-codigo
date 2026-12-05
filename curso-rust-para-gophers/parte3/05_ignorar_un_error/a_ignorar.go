package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	os.Remove("no-existe.txt")            // el error se pierde sin aviso
	n, _ := strconv.Atoi("cuarenta")      // y este también: n vale 0
	fmt.Println("n =", n)
}

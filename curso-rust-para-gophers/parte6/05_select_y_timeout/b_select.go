package main

import (
	"fmt"
	"time"
)

func main() {
	rapido := make(chan string)
	lento := make(chan string)
	go func() { time.Sleep(100 * time.Millisecond); rapido <- "réplica A" }()
	go func() { time.Sleep(300 * time.Millisecond); lento <- "réplica B" }()
	select { // gana el primero que llegue
	case r := <-rapido:
		fmt.Println("ganó", r)
	case r := <-lento:
		fmt.Println("ganó", r)
	}
}

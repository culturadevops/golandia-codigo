// 06 · El error que se pierde en un defer: Close() de algo que escribe.
package main

import (
	"errors"
	"fmt"
	"io"
	"os"
)

// disco simula un archivo cuyo Close falla al vaciar el búfer (lo que pasa con un disco lleno o un NFS caído).
type disco struct{}

func (disco) Write(p []byte) (int, error) { return len(p), nil }
func (disco) Close() error                { return errors.New("close: no queda espacio en el dispositivo") }

func abrir() io.WriteCloser { return disco{} }

func guardarMal(datos []byte) error {
	f := abrir()
	defer f.Close() // el error de Close se tira a la basura
	_, err := f.Write(datos)
	return err
}

func guardar(datos []byte) (err error) {
	f := abrir()
	defer func() {
		err = errors.Join(err, f.Close()) // retorno con nombre: el error de Close llega a quien llamó
	}()
	_, err = f.Write(datos)
	return err
}

func guardarDeVerdad(ruta string, datos []byte) (err error) {
	f, err := os.Create(ruta)
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, f.Close()) }()
	_, err = f.Write(datos)
	return err
}

func main() {
	fmt.Println("guardarMal:", guardarMal([]byte("pedido 1")))
	fmt.Println("guardar:   ", guardar([]byte("pedido 1")))
	fmt.Println("archivo real en /tmp:", guardarDeVerdad("/tmp/pedido.txt", []byte("pedido 1")))
	fmt.Println("archivo real en ruta imposible:", guardarDeVerdad("/no/existe/pedido.txt", []byte("x")))
}

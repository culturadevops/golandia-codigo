// kvbanco — el MISMO cliente para etcd y para TiKV (golandia, «etcd contra TiKV»).
//
// Por qué no go-ycsb: su driver de etcd guarda los campos en JSON (los []byte en base64) y el de TiKV con su propio códec,
// así que cada base guardaría un tamaño distinto. Aquí los dos reciben exactamente las mismas claves y los mismos bytes.
//
//	kvbanco -db etcd|tikv -ep host:puerto -fase carga|leer|escribir|mixto|contar [-n 100000] [-ops 100000] [-c 32] [-tam 1000]
//
// El valor de cada clave es una función de la clave (v1 en la carga, v2 al actualizar), así el estado final no depende del orden
// en que lleguen las escrituras y se puede comparar entre las dos bases con «contar» (número de claves + huella sha256).
// Imprime una línea «RES {json}».
package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"hash/fnv"
	"math/rand/v2"
	"os"
	"slices"
	"sync"
	"sync/atomic"
	"time"

	"github.com/tikv/client-go/v2/config"
	"github.com/tikv/client-go/v2/rawkv"
	clientv3 "go.etcd.io/etcd/client/v3"
)

type KV interface {
	Put(ctx context.Context, k, v []byte) error
	Get(ctx context.Context, k []byte) ([]byte, error)
	// Scan devuelve hasta lim pares con clave >= desde y < hasta.
	Scan(ctx context.Context, desde, hasta []byte, lim int) ([][2][]byte, error)
	Close()
}

type etcdKV struct {
	c   *clientv3.Client
	ser bool // -serializable: lectura del nodo local, sin ReadIndex (solo para el diagnóstico)
}

func (e etcdKV) Put(ctx context.Context, k, v []byte) error {
	_, err := e.c.Put(ctx, string(k), string(v))
	return err
}
func (e etcdKV) Get(ctx context.Context, k []byte) ([]byte, error) {
	var opts []clientv3.OpOption
	if e.ser {
		opts = append(opts, clientv3.WithSerializable())
	}
	r, err := e.c.Get(ctx, string(k), opts...)
	if err != nil || len(r.Kvs) == 0 {
		return nil, err
	}
	return r.Kvs[0].Value, nil
}
func (e etcdKV) Scan(ctx context.Context, desde, hasta []byte, lim int) ([][2][]byte, error) {
	r, err := e.c.Get(ctx, string(desde), clientv3.WithRange(string(hasta)), clientv3.WithLimit(int64(lim)),
		clientv3.WithSort(clientv3.SortByKey, clientv3.SortAscend))
	if err != nil {
		return nil, err
	}
	out := make([][2][]byte, 0, len(r.Kvs))
	for _, kv := range r.Kvs {
		out = append(out, [2][]byte{kv.Key, kv.Value})
	}
	return out, nil
}
func (e etcdKV) Close() { e.c.Close() }

type tikvKV struct{ c *rawkv.Client }

func (t tikvKV) Put(ctx context.Context, k, v []byte) error         { return t.c.Put(ctx, k, v) }
func (t tikvKV) Get(ctx context.Context, k []byte) ([]byte, error) { return t.c.Get(ctx, k) }
func (t tikvKV) Scan(ctx context.Context, desde, hasta []byte, lim int) ([][2][]byte, error) {
	ks, vs, err := t.c.Scan(ctx, desde, hasta, lim)
	if err != nil {
		return nil, err
	}
	out := make([][2][]byte, len(ks))
	for i := range ks {
		out[i] = [2][]byte{ks[i], vs[i]}
	}
	return out, nil
}
func (t tikvKV) Close() { t.c.Close() }

func clave(i int) []byte { return []byte(fmt.Sprintf("usuario/%08d", i)) }

// valor: tam bytes pseudoaleatorios que dependen solo de la clave y de la versión (1 = carga, 2 = actualización).
func valor(k []byte, ver uint64, tam int) []byte {
	h := fnv.New64a()
	h.Write(k)
	r := rand.New(rand.NewPCG(h.Sum64(), ver))
	b := make([]byte, tam)
	for i := 0; i < tam; i += 8 {
		var x [8]byte
		binary.LittleEndian.PutUint64(x[:], r.Uint64())
		copy(b[i:], x[:])
	}
	return b
}

type resultado struct {
	Fase     string  `json:"fase"`
	DB       string  `json:"db"`
	Ops      int64   `json:"ops"`
	S        float64 `json:"s"`
	OpsS     float64 `json:"ops_s"`
	P50us    float64 `json:"p50_us"`
	P99us    float64 `json:"p99_us"`
	Errores  int64   `json:"errores"`
	Malos    int64   `json:"malos"`
	Primero  string  `json:"primer_error,omitempty"`
	Claves   int     `json:"claves,omitempty"`
	Bytes    int64   `json:"bytes,omitempty"`
	Huella   string  `json:"huella,omitempty"`
	Lecturas int64   `json:"lecturas,omitempty"`
}

func main() {
	db := flag.String("db", "etcd", "etcd|tikv")
	ep := flag.String("ep", "", "etcd: host:2379 · tikv: el PD, host:2379")
	fase := flag.String("fase", "carga", "carga|leer|escribir|mixto|contar")
	n := flag.Int("n", 100000, "claves")
	ops := flag.Int("ops", 100000, "operaciones (leer/escribir/mixto)")
	c := flag.Int("c", 32, "peticiones a la vez")
	tam := flag.Int("tam", 1000, "bytes por valor")
	semilla := flag.Uint64("semilla", 7, "semilla de las claves al azar")
	serializable := flag.Bool("serializable", false, "etcd: lecturas serializables (diagnóstico; por defecto, linealizables)")
	flag.Parse()

	ctx := context.Background()
	var kv KV
	switch *db {
	case "etcd":
		cl, err := clientv3.New(clientv3.Config{Endpoints: []string{*ep}, DialTimeout: 10 * time.Second})
		if err != nil {
			fmt.Println("ERROR", err)
			os.Exit(1)
		}
		kv = etcdKV{c: cl, ser: *serializable}
	case "tikv":
		cl, err := rawkv.NewClientWithOpts(ctx, []string{*ep}, rawkv.WithSecurity(config.Security{}))
		if err != nil {
			fmt.Println("ERROR", err)
			os.Exit(1)
		}
		kv = tikvKV{cl}
	}
	defer kv.Close()

	res := resultado{Fase: *fase, DB: *db}
	if *fase == "contar" {
		t0 := time.Now()
		h := sha256.New()
		desde, hasta := []byte("usuario/"), []byte("usuario0")
		for {
			pares, err := kv.Scan(ctx, desde, hasta, 1000)
			if err != nil {
				fmt.Println("ERROR", err)
				os.Exit(1)
			}
			for _, p := range pares {
				s := sha256.Sum256(p[1])
				h.Write(p[0])
				h.Write(s[:])
				res.Claves++
				res.Bytes += int64(len(p[1]))
			}
			if len(pares) < 1000 {
				break
			}
			desde = append(slices.Clone(pares[len(pares)-1][0]), 0)
		}
		res.Huella = hex.EncodeToString(h.Sum(nil))[:16]
		res.S = time.Since(t0).Seconds()
		imprimir(res)
		return
	}

	total := *ops
	if *fase == "carga" {
		total = *n
	}
	var sig, errores, malos, lecturas atomic.Int64
	var primero atomic.Value
	lats := make([][]time.Duration, *c)
	var wg sync.WaitGroup
	t0 := time.Now()
	for w := 0; w < *c; w++ {
		wg.Add(1)
		go func(w int) {
			defer wg.Done()
			for {
				i := int(sig.Add(1)) - 1
				if i >= total {
					return
				}
				// la clave y si se lee o se escribe salen del NÚMERO DE OPERACIÓN, no del hilo:
				// así el estado final no depende de cuántas operaciones tomó cada goroutine.
				r := rand.New(rand.NewPCG(*semilla, uint64(i)))
				var k []byte
				if *fase == "carga" {
					k = clave(i)
				} else {
					k = clave(r.IntN(*n))
				}
				leer := *fase == "leer" || (*fase == "mixto" && r.IntN(2) == 0)
				t := time.Now()
				var err error
				switch {
				case *fase == "carga":
					err = kv.Put(ctx, k, valor(k, 1, *tam))
				case leer:
					var v []byte
					v, err = kv.Get(ctx, k)
					lecturas.Add(1)
					if err == nil && !bytes.Equal(v, valor(k, 1, *tam)) && !bytes.Equal(v, valor(k, 2, *tam)) {
						malos.Add(1)
					}
				default:
					err = kv.Put(ctx, k, valor(k, 2, *tam))
				}
				lats[w] = append(lats[w], time.Since(t))
				if err != nil {
					errores.Add(1)
					primero.CompareAndSwap(nil, err.Error())
				}
			}
		}(w)
	}
	wg.Wait()
	res.S = time.Since(t0).Seconds()
	todas := slices.Concat(lats...)
	slices.Sort(todas)
	res.Ops = int64(len(todas))
	res.OpsS = float64(res.Ops) / res.S
	res.P50us = float64(todas[len(todas)/2].Microseconds())
	res.P99us = float64(todas[len(todas)*99/100].Microseconds())
	res.Errores, res.Malos, res.Lecturas = errores.Load(), malos.Load(), lecturas.Load()
	if p := primero.Load(); p != nil {
		res.Primero = p.(string)
	}
	imprimir(res)
}

func imprimir(r resultado) {
	b, _ := json.Marshal(r)
	fmt.Println("RES " + string(b))
}

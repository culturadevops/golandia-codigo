// banco-gorm — golandia, «GORM (Go) contra SeaORM (Rust)». El mismo trabajo que rust/src/main.rs, fase por fase.
//
//	banco <fase> <dsn>     fases: insertar | lote | por_id | con_posts | actualizar
//
// El esquema lo crea el orquestador con esquema.sql (no AutoMigrate), así las dos bases son idénticas.
// Imprime una línea «RES {json}» con el tiempo, las operaciones por segundo, la CPU del proceso (getrusage) y su memoria máxima.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

type Usuario struct {
	ID     int64 `gorm:"primaryKey"`
	Nombre string
	Email  string
	Edad   int32
	Posts  []Post `gorm:"foreignKey:UsuarioID"`
}

func (Usuario) TableName() string { return "usuarios" }

type Post struct {
	ID        int64 `gorm:"primaryKey"`
	UsuarioID int64
	Titulo    string
	Cuerpo    string
}

func (Post) TableName() string { return "posts" }

const (
	nUsuarios = 10000
	nPosts    = 50000
	nPorID    = 200000
	nPaginas  = 5000
	hilos     = 16
)

func cuerpo(j int) string { return strings.Repeat(fmt.Sprintf("%06d ", j), 30)[:200] }

// hilosSO: hilos del sistema operativo del proceso al terminar la fase (/proc/self/status)
func hilosSO() string {
	b, _ := os.ReadFile("/proc/self/status")
	for _, l := range strings.Split(string(b), "\n") {
		if strings.HasPrefix(l, "Threads:") {
			return strings.TrimSpace(l[8:])
		}
	}
	return "?"
}

func cpu() (float64, int64) {
	var r syscall.Rusage
	syscall.Getrusage(syscall.RUSAGE_SELF, &r)
	return float64(r.Utime.Sec+r.Stime.Sec) + float64(r.Utime.Usec+r.Stime.Usec)/1e6, r.Maxrss
}

func main() {
	fase, dsn := os.Args[1], os.Args[2]
	// De fábrica, GORM envuelve cada Create/Update en su propia transacción. GORM_SIN_TX=1 la quita (variante, se informa aparte).
	sinTx := os.Getenv("GORM_SIN_TX") == "1"
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{Logger: logger.Default.LogMode(logger.Silent), SkipDefaultTransaction: sinTx})
	if err != nil {
		fmt.Println("ERROR", err)
		os.Exit(1)
	}
	sqlDB, _ := db.DB()
	sqlDB.SetMaxOpenConns(hilos)
	sqlDB.SetMaxIdleConns(hilos)

	var errores atomic.Int64
	var primero atomic.Value
	falla := func(e error) {
		if e != nil {
			errores.Add(1)
			primero.CompareAndSwap(nil, e.Error())
		}
	}
	comprobacion := int64(0)
	c0, _ := cpu()
	t0 := time.Now()
	ops := 0
	switch fase {
	case "insertar": // uno a uno, una sola conexión
		for i := 1; i <= nUsuarios; i++ {
			u := Usuario{Nombre: fmt.Sprintf("usuario %05d", i), Email: fmt.Sprintf("u%05d@ejemplo.invalid", i), Edad: int32(18 + i%80)}
			falla(db.Create(&u).Error)
		}
		ops = nUsuarios
	case "lote": // 50.000 posts en lotes de 1.000
		ps := make([]Post, 0, nPosts)
		for j := 1; j <= nPosts; j++ {
			ps = append(ps, Post{UsuarioID: int64(j%nUsuarios + 1), Titulo: fmt.Sprintf("post %06d", j), Cuerpo: cuerpo(j)})
		}
		falla(db.CreateInBatches(ps, 1000).Error)
		ops = nPosts
	case "por_id": // 20.000 búsquedas por clave, 16 a la vez
		var sig atomic.Int64
		var suma atomic.Int64
		var wg sync.WaitGroup
		for w := 0; w < hilos; w++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for {
					k := sig.Add(1)
					if k > nPorID {
						return
					}
					id := (k*7919)%nUsuarios + 1
					var u Usuario
					falla(db.First(&u, id).Error)
					suma.Add(int64(u.Edad))
				}
			}()
		}
		wg.Wait()
		comprobacion, ops = suma.Load(), nPorID
	case "con_posts": // 300 páginas de 20 usuarios, cada una con sus posts (Preload)
		var total atomic.Int64
		var sig atomic.Int64
		var wg sync.WaitGroup
		for w := 0; w < hilos; w++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for {
					k := sig.Add(1)
					if k > nPaginas {
						return
					}
					desde := (k*37)%(nUsuarios-20) + 1
					var us []Usuario
					falla(db.Preload("Posts").Where("id BETWEEN ? AND ?", desde, desde+19).Order("id").Find(&us).Error)
					for _, u := range us {
						total.Add(int64(len(u.Posts)))
					}
				}
			}()
		}
		wg.Wait()
		comprobacion, ops = total.Load(), nPaginas
	case "actualizar": // 10.000 UPDATE de una columna, 16 a la vez
		var sig atomic.Int64
		var wg sync.WaitGroup
		for w := 0; w < hilos; w++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for {
					id := sig.Add(1)
					if id > nUsuarios {
						return
					}
					falla(db.Model(&Usuario{ID: id}).Update("edad", gorm.Expr("edad + 1")).Error)
				}
			}()
		}
		wg.Wait()
		ops = nUsuarios
	}
	s := time.Since(t0).Seconds()
	c1, rss := cpu()
	nombre := "gorm"
	if sinTx {
		nombre = "gorm-sin-tx"
	}
	res := map[string]any{"fase": fase, "orm": nombre, "s": s, "ops": ops, "ops_s": float64(ops) / s, "cpu_s": c1 - c0,
		"rss_kb": rss, "errores": errores.Load(), "comprobacion": comprobacion, "hilos_so": hilosSO()}
	if p := primero.Load(); p != nil {
		res["primer_error"] = p
	}
	b, _ := json.Marshal(res)
	fmt.Println("RES " + string(b))
}

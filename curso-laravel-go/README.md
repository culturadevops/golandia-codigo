# Curso de Laravel Go — Golandia (miembros)

Código de estos vídeos del canal Golandia:

- [Curso de Laravel Go parte 1 de 6: instalación, estructura y primera ruta](https://youtu.be/ZxdyyZ7Vlwo) (miembros)
- [Curso de Laravel Go parte 2 de 6: rutas, handlers y respuestas](https://youtu.be/eXDCvmaEOg8) (miembros)
- [Curso de Laravel Go parte 3 de 6: base de datos, migraciones y modelos](https://youtu.be/ZdnQkda7Y0I) (miembros)
- [Curso de Laravel Go parte 4 de 6: validación y autenticación](https://youtu.be/16wkrt4X3A8) (miembros)
- [Curso de Laravel Go parte 5 de 6: colas, tareas en paralelo y workflows](https://youtu.be/LwoatjzJ2pM) (miembros)
- [Curso de Laravel Go parte 6 de 6: pruebas y despliegue en una imagen Docker](https://youtu.be/rt60Ap2jBRQ) (miembros)

> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/ZxdyyZ7Vlwo**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/eXDCvmaEOg8**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/ZdnQkda7Y0I**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/16wkrt4X3A8**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/LwoatjzJ2pM**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/rt60Ap2jBRQ**

---

El código de las 6 partes del curso, ejecutable. Un solo programa de ejemplo que crece de parte en
parte: **una API de inventario** (productos, stock, ventas, avisos de stock bajo y reabastecimiento).

**Versión: `go.laravel.com v0.2.0`** (beta), creada con `laravel new inventario --go` y el CLI de Laravel 0.5.0,
Go 1.27.4, Node 24 y PostgreSQL 18.6. Laravel para Go está en beta: antes de la 1.0 la API puede cambiar.
La v0.2.0 (3-dic-2026) ya cambió cosas de la v0.1.2 (por ejemplo, `auth.Ability` recibe un `context.Context`).
Si `laravel new` te da otra versión, mira `go.mod` y la guía de actualización del framework.

| parte | tema | lecciones |
|---|---|---|
| `parte1/` | Instalar el CLI, `laravel new --go`, la estructura, la base de datos, la primera ruta y el binario | 5 |
| `parte2/` | Handlers, parámetros y `Where`, cadena de consulta, rutas de recurso, `Created`/`NoContent`, una vista HTML | 4 |
| `parte3/` | Migraciones, el modelo, seeders, consultas y paginación, transacciones | 5 |
| `parte4/` | Validación (`Rules`, mensajes en español, `Sometimes` para PATCH), tokens de API y una guardia con `auth.Via` | 5 |
| `parte5/` | Colas (`make:job`, `queue:work`), `task.Run`, un workflow con una espera, tareas programadas | 4 |
| `parte6/` | Pruebas (`tests.New`, `queuetest`), una prueba que falla, la imagen Docker y la puesta en producción | 4 |

Cada lección es una carpeta con su `demo.sh` y los archivos que copia encima de la app. La app vive dentro
del contenedor (`/w/inventario`); la lección 1.1 la crea y las demás la van cambiando, en orden.

## Correrlo

Solo hace falta Docker y Python 3.10+:

    python ejecutar_todo.py                  # las 27 lecciones, en Docker; reescribe SALIDA.md (~2-3 min)
    python ejecutar_todo.py parte4           # solo la parte 4 por pantalla (lo de antes corre en silencio)
    python ejecutar_todo.py parte5/03        # solo esa lección

`SALIDA.md` es la salida literal de la última corrida: de ahí sale todo lo que se ve en los vídeos.

## Lo que crea en Docker (todo con el prefijo `gl-clg-`)

- imagen `gl-clg-constructor:1` (`docker/Dockerfile`: Go 1.27.4, Node 24, Git, psql, el cliente de Docker y el CLI de Laravel);
- red `gl-clg` (subred 10.90.31.0/24) y los contenedores `gl-clg-pg` (Postgres, con `--rm`) y `gl-clg-curso`;
- la parte 6 construye la imagen `gl-clg-inventario:1` y levanta `gl-clg-app`, que se borra al terminar.
  Para construirla, el contenedor del curso usa el Docker del anfitrión por `/var/run/docker.sock`.

Para quitarlo todo, por su nombre: `docker rmi gl-clg-inventario:1 gl-clg-constructor:1` y `docker network rm gl-clg`.

## Credenciales: todas de desarrollo

- Postgres: usuario `postgres`, clave `postgres`, base `inventario` (y `produccion` en la lección 6.4). Solo existen
  dentro de la red `gl-clg` mientras corre el curso.
- El usuario de prueba lo crea el seeder del esqueleto: `test@example.com` con la contraseña `password`.
- `APP_KEY`: la genera `laravel new` dentro del contenedor y no se guarda en el repositorio; en `SALIDA.md` sale
  como `base64:(oculta)`. La lección 6.4 genera otra con `./app key:generate --show` para «producción».
- Los tokens de API que salen en `SALIDA.md` son de una base que se borra al terminar.

## Documentación oficial

- https://laravel.com/go/docs/installation (instalación) y el resto de guías en https://laravel.com/go/docs
- Esqueleto: https://github.com/laravel/go · Framework (`go.laravel.com`): https://github.com/laravel/go-framework

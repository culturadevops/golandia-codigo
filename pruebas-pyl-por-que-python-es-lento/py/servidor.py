# servidor.py — FastAPI + asyncpg. Las mismas 4 rutas que go/servidor/main.go.
#   /salud           → {"ok":true}
#   /espera          → una consulta que ESPERA 20 ms en Postgres (select pg_sleep(0.02))
#   /fila/{id}       → una fila por clave primaria
#   /calcula         → trabajo(0, 20000): CPU pura, sin base de datos
import os
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI

from trabajo import trabajo

POOL = int(os.environ.get("POOL", "8"))
pool = None


@asynccontextmanager
async def vida(app):
    global pool
    pool = await asyncpg.create_pool(os.environ["DSN"], min_size=POOL, max_size=POOL)
    yield
    await pool.close()


app = FastAPI(lifespan=vida)


@app.get("/salud")
async def salud():
    return {"ok": True}


@app.get("/espera")
async def espera():
    async with pool.acquire() as c:
        await c.execute("select pg_sleep(0.02)")
    return {"ok": True}


@app.get("/fila/{id}")
async def fila(id: int):
    async with pool.acquire() as c:
        r = await c.fetchrow("select id, nombre, precio::text from productos where id = $1", id)
    return {"id": r["id"], "nombre": r["nombre"], "precio": r["precio"]}


@app.get("/calcula")
async def calcula():
    return {"s": trabajo(0, 20000)}

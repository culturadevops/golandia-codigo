# -*- coding: utf-8 -*-
"""cliente.py — el MISMO cliente S3 (boto3) contra MinIO y contra Garage. golandia 1018.

    python /cliente.py <endpoint> <access> <secret> <region> <bucket> <fase> <rep>

Imprime UNA línea «RES {json}». Sin reintentos (total_max_attempts=1): un error se cuenta, no se esconde.
Los datos son bytes pseudoaleatorios con semilla fija por clave (no se comprimen), así se pueden regenerar para comprobar
cada GET byte a byte (sha256).
Concurrencia: 4 procesos × 8 hilos = 32 peticiones a la vez (con hilos solos, el GIL de Python frenaba al cliente).
"""
import hashlib
import io
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.config import Config

PROC, HILOS = 4, 8
CHICOS, T_CHICO = 4000, 4 * 1024
MEDIANOS, T_MEDIANO = 200, 1024 * 1024
T_GRANDE = 256 * 1024 * 1024


def datos(clave, n):
    return random.Random(clave).randbytes(n)


def cliente(a):
    ep, ak, sk, reg = a
    return boto3.client("s3", endpoint_url=ep, aws_access_key_id=ak, aws_secret_access_key=sk, region_name=reg,
                        config=Config(signature_version="s3v4", s3={"addressing_style": "path"},
                                      retries={"total_max_attempts": 1}, max_pool_connections=HILOS * 2,
                                      connect_timeout=10, read_timeout=120))


def _trozo(args):
    acc, a, bucket, claves, tam = args
    c = cliente(a)
    errores, malos, primero = 0, 0, None

    def una(k):
        nonlocal errores, malos, primero
        try:
            if acc == "put":
                c.put_object(Bucket=bucket, Key=k, Body=datos(k, tam))
            else:
                b = c.get_object(Bucket=bucket, Key=k)["Body"].read()
                if hashlib.sha256(b).digest() != hashlib.sha256(datos(k, tam)).digest():
                    malos += 1
        except Exception as e:  # noqa: BLE001 — se cuenta y se informa el primero
            errores += 1
            primero = primero or repr(e)[:300]

    with ThreadPoolExecutor(HILOS) as ex:
        list(ex.map(una, claves))
    return errores, malos, primero


def lote(acc, a, bucket, claves, tam):
    partes = [claves[i::PROC] for i in range(PROC)]
    t0 = time.perf_counter()
    with ProcessPoolExecutor(PROC) as ex:
        rs = list(ex.map(_trozo, [(acc, a, bucket, p, tam) for p in partes]))
    s = time.perf_counter() - t0
    err = sum(r[0] for r in rs)
    return {"s": round(s, 4), "n": len(claves), "ops_s": round(len(claves) / s, 1), "mib_s": round(len(claves) * tam / s / 1048576, 2),
            "errores": err, "malos": sum(r[1] for r in rs), "primer_error": next((r[2] for r in rs if r[2]), None)}


def main():
    ep, ak, sk, reg, bucket, fase, rep = sys.argv[1:8]
    a = (ep, ak, sk, reg)
    c = cliente(a)
    res = {"fase": fase, "rep": rep}
    if fase == "bucket":
        try:
            c.create_bucket(Bucket=bucket)
            res["creado"] = True
        except Exception as e:  # noqa: BLE001
            res["creado"] = repr(e)[:200]
    elif fase in ("chicos-put", "chicos-get"):
        claves = [f"chicos/{rep}/{i:05d}.bin" for i in range(CHICOS)]
        res.update(lote(fase.split("-")[1], a, bucket, claves, T_CHICO))
    elif fase in ("medianos-put", "medianos-get"):
        claves = [f"medianos/{rep}/{i:04d}.bin" for i in range(MEDIANOS)]
        res.update(lote(fase.split("-")[1], a, bucket, claves, T_MEDIANO))
    elif fase in ("chicos-list", "todo-list"):
        pref = f"chicos/{rep}/" if fase == "chicos-list" else ""
        t0 = time.perf_counter()
        n, total, h = 0, 0, hashlib.sha256()
        for pag in c.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=pref):
            for o in pag.get("Contents", []):
                n += 1
                total += o["Size"]
                h.update(f"{o['Key']} {o['Size']}\n".encode())
        res.update({"s": round(time.perf_counter() - t0, 4), "objetos": n, "bytes": total, "huella": h.hexdigest()[:16]})
    elif fase == "chicos-del":
        claves = [f"chicos/{rep}/{i:05d}.bin" for i in range(CHICOS)]
        t0 = time.perf_counter()
        err = 0
        for i in range(0, len(claves), 1000):
            r = c.delete_objects(Bucket=bucket, Delete={"Objects": [{"Key": k} for k in claves[i:i + 1000]], "Quiet": True})
            err += len(r.get("Errors", []))
        res.update({"s": round(time.perf_counter() - t0, 4), "n": len(claves), "errores": err})
    elif fase in ("grande-put", "grande-get"):
        k = f"grande/{rep}.bin"
        cfg = TransferConfig(multipart_threshold=16 * 1048576, multipart_chunksize=16 * 1048576, max_concurrency=4)
        esperado = hashlib.sha256(datos(k, T_GRANDE)).hexdigest()
        if fase == "grande-put":
            buf = io.BytesIO(datos(k, T_GRANDE))
            t0 = time.perf_counter()
            c.upload_fileobj(buf, bucket, k, Config=cfg)
        else:
            buf = io.BytesIO()
            t0 = time.perf_counter()
            c.download_fileobj(bucket, k, buf, Config=cfg)
        s = time.perf_counter() - t0
        res.update({"s": round(s, 4), "mib_s": round(T_GRANDE / s / 1048576, 2)})
        if fase == "grande-get":
            res["igual"] = hashlib.sha256(buf.getvalue()).hexdigest() == esperado
    print("RES " + json.dumps(res), flush=True)


if __name__ == "__main__":
    main()

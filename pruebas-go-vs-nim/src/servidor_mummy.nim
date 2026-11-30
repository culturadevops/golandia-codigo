# El servidor de «¿Go o Nim?» (golandia 985) con mummy: varios hilos trabajadores (HILOS=n) y un hilo de red.
import std/[monotimes, times, cpuinfo, os, strutils]
import mummy
import comun

let arranque = getMonoTime()

proc atender(req: Request) {.gcsafe.} =
  var cab: HttpHeaders
  cab["Content-Type"] = "application/json"
  let partes = req.uri.split('?', 1)
  let q = if partes.len > 1: partes[1] else: ""
  case partes[0]
  of "/suma": req.respond(200, cab, suma(num(q)))
  of "/trabajo": req.respond(200, cab, trabajo(num(q)))
  else: req.respond(404)

let hilos = parseInt(getEnv("HILOS", "2"))
let servidor = newServer(atender, workerThreads = hilos)
stderr.writeLine "LISTO_EN_MS " & $(inMicroseconds(getMonoTime() - arranque).float / 1000) & " NUCLEOS " &
  $countProcessors() & " HILOS " & $hilos & " (mummy)"
servidor.serve(Port(8080), "0.0.0.0")

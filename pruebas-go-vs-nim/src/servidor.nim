# El servidor de «¿Go o Nim?» (golandia 985) con la librería estándar: std/asynchttpserver.
# Un solo hilo: un bucle de eventos (asyncdispatch) atiende todas las conexiones.
import std/[asynchttpserver, asyncdispatch, monotimes, times, cpuinfo, os]
import comun

let arranque = getMonoTime()

proc atender(req: Request) {.async, gcsafe.} =
  let cab = newHttpHeaders({"Content-Type": "application/json"})
  case req.url.path
  of "/suma": await req.respond(Http200, suma(num(req.url.query)), cab)
  of "/trabajo": await req.respond(Http200, trabajo(num(req.url.query)), cab)
  else: await req.respond(Http404, "")

proc main() {.async.} =
  var servidor = newAsyncHttpServer()
  servidor.listen(Port(8080), "0.0.0.0")
  stderr.writeLine "LISTO_EN_MS " & $(inMicroseconds(getMonoTime() - arranque).float / 1000) & " NUCLEOS " &
    $countProcessors() & " HILOS 1 (asynchttpserver)"
  while true:
    if servidor.shouldAcceptRequest():
      await servidor.acceptRequest(atender)
    else:
      await sleepAsync(10)

waitFor main()

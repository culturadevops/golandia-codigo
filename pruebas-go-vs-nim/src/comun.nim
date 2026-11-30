# El trabajo de «¿Go o Nim?» (golandia 985), común a los dos servidores. Mismo contrato que toda la serie
# «¿Go o X? Lo medí»: /suma (CPU) y /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo
# resultado que el servidor de Go (recursos/pruebas-go-java-revancha/go/main.go).
import std/[tables, algorithm, monotimes, times, strutils, uri]

type Item = ref object   # ref: un puntero, como el *item de Go
  id, valor: int
  nombre: string

proc num*(query: string): int =
  for k, v in decodeQuery(query):
    if k == "n":
      try: return parseInt(v) except ValueError: return 0
  0

proc suma*(n: int): string =
  let t0 = getMonoTime()
  var s = 0'u64
  var i = 1'u64
  while i <= uint64(n):
    s += i * i mod 1000003'u64
    inc i
  let ns = inNanoseconds(getMonoTime() - t0)
  "{\"lang\":\"nim\",\"n\":" & $n & ",\"suma\":" & $s & ",\"ns\":" & $ns & "}"

proc trabajo*(n: int): string =
  let t0 = getMonoTime()
  var m = initTable[string, Item](n)
  for i in 0 ..< n:
    let it = Item(id: i, nombre: "item-" & $i, valor: (i * 7919) mod 1000)
    m[it.nombre] = it
  var lista = newSeqOfCap[Item](m.len)
  var total = 0
  for it in m.values:
    lista.add it
    total += it.valor
  lista.sort(proc (a, b: Item): int =
    if a.valor != b.valor: cmp(a.valor, b.valor) else: cmp(a.id, b.id))
  var b = newStringOfCap(4096)
  b.add "{\"lang\":\"nim\",\"n\":"; b.add $n
  b.add ",\"total\":"; b.add $total
  b.add ",\"primeros\":["
  for i in 0 ..< min(50, lista.len):
    if i > 0: b.add ','
    let it = lista[i]
    b.add "{\"id\":"; b.add $it.id
    b.add ",\"nombre\":\""; b.add it.nombre
    b.add "\",\"valor\":"; b.add $it.valor
    b.add '}'
  b.add "],\"ns\":"; b.add $inNanoseconds(getMonoTime() - t0)
  b.add '}'
  b

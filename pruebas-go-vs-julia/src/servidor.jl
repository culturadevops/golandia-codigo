# El servidor de «¿Go o Julia?» (golandia 1007). Mismo contrato que toda la serie «¿Go o X? Lo medí»:
# /suma (CPU) y /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el
# servidor de Go (recursos/pruebas-go-java-revancha/go/main.go). Julia no trae servidor HTTP en su librería
# estándar: se usa HTTP.jl, el de facto. Los hilos los decide JULIA_NUM_THREADS (por defecto, 1).
const ARRANQUE = time_ns()
using HTTP

struct Item
    id::Int
    nombre::String
    valor::Int
end

function suma(n::Int)
    t0 = time_ns()
    s = UInt64(0)
    i = UInt64(1)
    while i <= n
        s += i * i % UInt64(1000003)
        i += 1
    end
    ns = time_ns() - t0
    "{\"lang\":\"julia\",\"n\":$n,\"suma\":$s,\"ns\":$ns}"
end

function trabajo(n::Int)
    t0 = time_ns()
    m = Dict{String,Item}()
    sizehint!(m, n)
    for i in 0:n-1
        it = Item(i, "item-" * string(i), (i * 7919) % 1000)
        m[it.nombre] = it
    end
    lista = Vector{Item}()
    sizehint!(lista, length(m))
    total = 0
    for it in values(m)
        push!(lista, it)
        total += it.valor
    end
    sort!(lista, lt = (a, b) -> a.valor != b.valor ? a.valor < b.valor : a.id < b.id)
    io = IOBuffer()
    print(io, "{\"lang\":\"julia\",\"n\":", n, ",\"total\":", total, ",\"primeros\":[")
    for i in 1:min(50, length(lista))
        i > 1 && print(io, ',')
        it = lista[i]
        print(io, "{\"id\":", it.id, ",\"nombre\":\"", it.nombre, "\",\"valor\":", it.valor, "}")
    end
    print(io, "],\"ns\":", time_ns() - t0, "}")
    String(take!(io))
end

const CAB = ["Content-Type" => "application/json"]

function atender(req::HTTP.Request)
    u = HTTP.URI(req.target)
    n = something(tryparse(Int, get(HTTP.queryparams(u), "n", "0")), 0)
    u.path == "/suma" && return HTTP.Response(200, CAB, suma(n))
    u.path == "/trabajo" && return HTTP.Response(200, CAB, trabajo(n))
    HTTP.Response(404)
end

println(stderr, "LISTO_EN_MS ", (time_ns() - ARRANQUE) / 1e6, " NUCLEOS ", Sys.CPU_THREADS, " HILOS ", Threads.nthreads())
HTTP.serve(atender, "0.0.0.0", 8080)

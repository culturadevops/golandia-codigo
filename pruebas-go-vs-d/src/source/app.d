// El servidor de «¿Go o D?» (golandia 984). Mismo contrato que toda la serie «¿Go o X? Lo medí»:
// /suma (CPU) y /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el
// servidor de Go (recursos/pruebas-go-java-revancha/go/main.go). D no trae servidor HTTP en su librería
// estándar (Phobos): se usa vibe-http, el de facto, sin el resto de vibe.d.
//
// vibe.d atiende por defecto en UN hilo (un bucle de eventos con fibras). Con HILOS=n se arrancan n hilos
// trabajadores, cada uno con su propio listenHTTP sobre el mismo puerto (reusePort).
import core.time : MonoTime;
import std.algorithm : sort;
import std.array : appender;
import std.conv : to;
import std.process : environment;
import std.stdio : stderr;
import std.parallelism : totalCPUs;
import vibe.core.core;
import vibe.http.server;

// Deja que el runtime de D lea DRT_GCOPT del entorno (sin ella, solo de la línea de órdenes). Sin la variable, el
// recolector se comporta igual que sin esta línea: así extra.py prueba opciones del GC sin recompilar.
extern (C) __gshared bool rt_envvars_enabled = true;

final class Item {
    int id;
    string nombre;
    int valor;
    this(int id, string nombre, int valor) { this.id = id; this.nombre = nombre; this.valor = valor; }
}

int num(HTTPServerRequest req) {
    try return req.query.get("n", "0").to!int;
    catch (Exception) return 0;
}

string suma(int n) {
    auto t0 = MonoTime.currTime;
    ulong s = 0;
    for (ulong i = 1; i <= n; i++)
        s += i * i % 1000003;
    auto ns = (MonoTime.currTime - t0).total!"nsecs";
    return `{"lang":"d","n":` ~ n.to!string ~ `,"suma":` ~ s.to!string ~ `,"ns":` ~ ns.to!string ~ `}`;
}

string trabajo(int n) {
    auto t0 = MonoTime.currTime;
    Item[string] m;
    foreach (i; 0 .. n) {
        auto it = new Item(i, "item-" ~ i.to!string, cast(int)((cast(long) i * 7919) % 1000));
        m[it.nombre] = it;
    }
    auto lista = new Item[](0);
    lista.reserve(m.length);
    int total = 0;
    foreach (it; m.byValue) {
        lista ~= it;
        total += it.valor;
    }
    lista.sort!((a, b) => a.valor != b.valor ? a.valor < b.valor : a.id < b.id);
    auto b = appender!string;
    b ~= `{"lang":"d","n":`; b ~= n.to!string;
    b ~= `,"total":`; b ~= total.to!string;
    b ~= `,"primeros":[`;
    foreach (i; 0 .. (lista.length < 50 ? lista.length : 50)) {
        if (i > 0) b ~= ',';
        auto it = lista[i];
        b ~= `{"id":`; b ~= it.id.to!string;
        b ~= `,"nombre":"`; b ~= it.nombre;
        b ~= `","valor":`; b ~= it.valor.to!string;
        b ~= '}';
    }
    b ~= `],"ns":`; b ~= (MonoTime.currTime - t0).total!"nsecs".to!string;
    b ~= '}';
    return b[];
}

void atender(HTTPServerRequest req, HTTPServerResponse res) {
    switch (req.requestPath.toString) {
        case "/suma": res.writeBody(suma(num(req)), "application/json"); break;
        case "/trabajo": res.writeBody(trabajo(num(req)), "application/json"); break;
        default: res.statusCode = 404; res.writeBody("");
    }
}

HTTPServerSettings ajustes() {
    auto s = new HTTPServerSettings;
    s.port = 8080;
    s.bindAddresses = ["0.0.0.0"];
    s.options |= HTTPServerOption.reusePort;
    return s;
}

void escuchar() nothrow {
    try listenHTTP(ajustes(), &atender);
    catch (Exception e) assert(false, e.msg);
}

void main() {
    auto t0 = MonoTime.currTime;
    auto hilos = environment.get("HILOS", "1").to!int;
    if (hilos > 1) {
        setupWorkerThreads(hilos);
        runWorkerTaskDist(&escuchar);
    } else {
        listenHTTP(ajustes(), &atender);
    }
    stderr.writefln("LISTO_EN_MS %.3f NUCLEOS %d HILOS %s", (MonoTime.currTime - t0).total!"usecs" / 1000.0, totalCPUs,
                    environment.get("HILOS", "1 (por defecto)"));
    stderr.flush();
    runApplication();
}

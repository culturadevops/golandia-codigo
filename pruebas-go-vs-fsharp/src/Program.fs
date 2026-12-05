// El servidor de «¿Go o F#?» (golandia). Mismo contrato que toda la serie «¿Go o X? Lo medí»: /suma (CPU) y
// /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el servidor de Go
// (recursos/pruebas-go-java-revancha/go/main.go). ASP.NET Core (Kestrel) con la API mínima, desde F#.
open System
open System.Collections.Generic
open System.Diagnostics
open System.Text
open Microsoft.AspNetCore.Builder
open Microsoft.AspNetCore.Http
open Microsoft.AspNetCore.Hosting
open Microsoft.Extensions.Hosting
open Microsoft.Extensions.Logging

let arranque = Stopwatch.GetTimestamp()

type Item = { Id: int; Nombre: string; Valor: int }

let ns (t0: int64) = int64 (Stopwatch.GetElapsedTime(t0).Ticks) * 100L

let suma (n: int) =
    let t0 = Stopwatch.GetTimestamp()
    let mutable s = 0UL
    for i in 1 .. n do
        s <- s + uint64 i * uint64 i % 1000003UL
    String.Concat("{\"lang\":\"fsharp\",\"n\":", string n, ",\"suma\":", string s, ",\"ns\":", string (ns t0), "}")

// Por defecto: Dictionary de .NET (mutable) + ResizeArray.Sort, como Go. MAPA=fsharp (solo SALIDA-extra): lo funcional de F#,
// Map inmutable + List.sortWith. Mismo resultado.
let funcional = Environment.GetEnvironmentVariable("MAPA") = "fsharp"

let comparar (a: Item) (b: Item) = if a.Valor <> b.Valor then compare a.Valor b.Valor else compare a.Id b.Id

let ordenadosMutable (n: int) =
    let m = Dictionary<string, Item>(n)
    for i in 0 .. n - 1 do
        let it = { Id = i; Nombre = "item-" + string i; Valor = (i * 7919) % 1000 }
        m[it.Nombre] <- it
    let lista = ResizeArray<Item>(m.Count)
    let mutable total = 0
    for it in m.Values do
        lista.Add it
        total <- total + it.Valor
    lista.Sort(fun a b -> comparar a b)
    lista.ToArray(), total

let ordenadosFuncional (n: int) =
    let m =
        Seq.fold (fun (acc: Map<string, Item>) i ->
                      let it = { Id = i; Nombre = "item-" + string i; Valor = (i * 7919) % 1000 }
                      Map.add it.Nombre it acc) Map.empty (seq { 0 .. n - 1 })
    let items = m |> Map.toList |> List.map snd
    let total = items |> List.sumBy (fun it -> it.Valor)
    List.toArray (List.sortWith comparar items), total

let trabajo (n: int) =
    let t0 = Stopwatch.GetTimestamp()
    let lista, total = if funcional then ordenadosFuncional n else ordenadosMutable n
    let sb = StringBuilder()
    sb.Append("{\"lang\":\"fsharp\",\"n\":").Append(n).Append(",\"total\":").Append(total).Append(",\"primeros\":[") |> ignore
    for i in 0 .. (min 50 lista.Length) - 1 do
        if i > 0 then sb.Append(',') |> ignore
        let it = lista[i]
        sb.Append("{\"id\":").Append(it.Id).Append(",\"nombre\":\"").Append(it.Nombre).Append("\",\"valor\":")
          .Append(it.Valor).Append('}') |> ignore
    sb.Append("],\"ns\":").Append(ns t0).Append('}') |> ignore
    sb.ToString()

let numero (ctx: HttpContext) =
    match Int32.TryParse(string ctx.Request.Query["n"]) with
    | true, v -> v
    | _ -> 0

[<EntryPoint>]
let main args =
    let builder = WebApplication.CreateSlimBuilder(args)
    builder.Logging.ClearProviders() |> ignore
    builder.WebHost.UseUrls("http://0.0.0.0:8080") |> ignore
    let app = builder.Build()
    app.MapGet("/suma", Func<HttpContext, IResult>(fun ctx -> Results.Text(suma (numero ctx), "application/json"))) |> ignore
    app.MapGet("/trabajo", Func<HttpContext, IResult>(fun ctx -> Results.Text(trabajo (numero ctx), "application/json"))) |> ignore
    app.Start()
    // Sin eprintfn: con Native AOT, el printf de F# se cae al arrancar (SALIDA-aot-printf.md).
    stderr.WriteLine(String.Concat("LISTO_EN_MS ", Stopwatch.GetElapsedTime(arranque).TotalMilliseconds.ToString("F3", Globalization.CultureInfo.InvariantCulture),
                                   " NUCLEOS ", string Environment.ProcessorCount))
    app.WaitForShutdown()
    0

# F# con Native AOT y eprintfn (golandia 1014, 2026-12-02 15:45)

El primer Program.fs imprimía la marca de arranque con `eprintfn "LISTO_EN_MS %.3f NUCLEOS %d" ...`. Con JIT funciona; publicado con `-p:PublishAot=true` compila (solo con avisos IL2026/IL3050/IL3053/IL2104) y al arrancar se cae:

```
$ dotnet publish -c Release -r linux-x64 -p:PublishAot=true   (avisos, extracto)
warning IL3050: ... MapGet(IEndpointRouteBuilder,String,Delegate) ... aren't compatible with native AOT applications.
/root/.nuget/packages/fsharp.core/11.0.101/lib/net10.0/FSharp.Core.dll : warning IL3053: Assembly 'FSharp.Core' produced AOT analysis warnings.
$ docker run --rm --ulimit core=1 --cpus 2 --memory 1g gl-ser-humo-fsaot:1
Unhandled exception. System.NotSupportedException: 'Microsoft.FSharp.Core.PrintfImpl+Specializations`3[System.IO.TextWriter,Microsoft.FSharp.Core.Unit,Microsoft.FSharp.Core.Unit].CaptureFinal1[System.Int32](Microsoft.FSharp.Core.PrintfImpl+Step[])' is missing native code. MethodInfo.MakeGenericMethod() is not compatible with AOT compilation. Inspect and fix AOT related warnings that were generated when the app was published. For more information see https://aka.ms/nativeaot-compatibility
   at System.Reflection.Runtime.MethodInfos.RuntimeNamedMethodInfo`1.GetUncachedMethodInvoker(RuntimeTypeInfo[], MemberInfo)
   at System.Reflection.Runtime.MethodInfos.RuntimeMethodInfo.Invoke(Object, BindingFlags, Binder, Object[], CultureInfo)
   ...
```

Arreglo: escribir esa línea con `stderr.WriteLine(String.Concat(...))` en vez de `eprintfn` (el formato de printf de F# arma funciones genéricas por reflexión, y AOT no tiene ese código).

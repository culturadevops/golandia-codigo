# Demos de «¿Go o clojure?» (2026-12-02 15:34)

> Regenerable con `python investigacion/demos_ser_2026_12_02.py clojure`. No son medidas de rendimiento.

## Qué recolector elige la JVM con 2 CPU y 1 GiB (sin opciones)

```
$ docker run --cpus 2 --memory 1g --entrypoint bash gl-ser-1013-clojure:1 -c java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize|ActiveProcessorCount'
int ActiveProcessorCount                     = -1                                        {product} {default}
   size_t MaxHeapSize                              = 268435456                                 {product} {ergonomic}
   size_t SoftMaxHeapSize                          = 268435456                              {manageable} {ergonomic}
     bool UseG1GC                                  = false                                     {product} {default}
     bool UseParallelGC                            = false                                     {product} {default}
     bool UseSerialGC                              = true                                      {product} {ergonomic}
     bool UseZGC                                   = false                                     {product} {default}
```

## Lo mismo con JAVA_TOOL_OPTIONS=-XX:+UseG1GC

```
$ docker run --cpus 2 --memory 1g -e JAVA_TOOL_OPTIONS=-XX:+UseG1GC --entrypoint bash gl-ser-1013-clojure:1 -c java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize'
size_t MaxHeapSize                              = 268435456                                 {product} {ergonomic}
   size_t SoftMaxHeapSize                          = 268435456                              {manageable} {ergonomic}
     bool UseG1GC                                  = true                                      {product} {environment}
     bool UseParallelGC                            = false                                     {product} {default}
     bool UseSerialGC                              = false                                     {product} {default}
     bool UseZGC                                   = false                                     {product} {default}
```

## Lo mismo con 2 GiB de memoria (para comparar)

```
$ docker run --cpus 2 --memory 2g --entrypoint bash gl-ser-1013-clojure:1 -c java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize'
size_t MaxHeapSize                              = 536870912                                 {product} {ergonomic}
   size_t SoftMaxHeapSize                          = 536870912                              {manageable} {ergonomic}
     bool UseG1GC                                  = true                                      {product} {ergonomic}
     bool UseParallelGC                            = false                                     {product} {default}
     bool UseSerialGC                              = false                                     {product} {default}
     bool UseZGC                                   = false                                     {product} {default}
```

## Cuánto pesa el uberjar y qué lleva dentro

```
$ docker run --entrypoint bash gl-ser-1013-clojure:1-etapa -c ls -l /servidor.jar | awk '{print $5, $9}'; cd /tmp && jar tf /servidor.jar | awk -F/ '{print $1"/"$2}' | sort | uniq -c | sort -rn | head -6
10863012 /servidor.jar
   2020 org/eclipse
    768 clojure/lang
    728 org/apache
    491 clojure/spec
    194 clojure/java
    192 clojure/core
```


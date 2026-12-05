;; El servidor de «¿Go o Clojure?» (golandia). Mismo contrato que toda la serie «¿Go o X? Lo medí»: /suma (CPU) y
;; /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el servidor de Go
;; (recursos/pruebas-go-java-revancha/go/main.go). Ring + Jetty (ring-jetty-adapter), el servidor por defecto de Ring.
;; LISTO_EN_MS = milisegundos desde que arrancó la JVM (uptime de RuntimeMXBean) hasta que Jetty escucha.
(ns servidor
  (:require [ring.adapter.jetty :as jetty]
            [clojure.string :as str])
  (:gen-class))

(set! *warn-on-reflection* true)

(defrecord Item [^long id ^String nombre ^long valor])

(defn suma [^long n]
  (let [t0 (System/nanoTime)
        s (loop [i 1 s 0]
            (if (<= i n)
              (recur (inc i) (+ s (rem (* i i) 1000003)))
              s))]
    (str "{\"lang\":\"clojure\",\"n\":" n ",\"suma\":" s ",\"ns\":" (- (System/nanoTime) t0) "}")))

;; Cómo se ordena. Por defecto, lo idiomático: sort-by con (juxt :valor :id), que arma un vector de dos por cada
;; comparación. ORDEN=comparador: un comparador escrito a mano, como el de Go (solo lo usa SALIDA-extra).
(def ^:private comparador?
  (= "comparador" (System/getenv "ORDEN")))

(defn- comparar [a b]
  (let [c (compare (:valor a) (:valor b))]
    (if (zero? c) (compare (:id a) (:id b)) c)))

(defn ordenar [lista]
  (if comparador?
    (sort comparar lista)
    (sort-by (juxt :valor :id) lista)))

;; /fases: el mismo trabajo partido en sus cuatro fases, en ms (solo para SALIDA-extra; no es parte del contrato).
(defn fases [^long n]
  (let [ms (fn [^long a ^long b] (/ (- b a) 1e6))
        t0 (System/nanoTime)
        m (persistent!
            (reduce (fn [m i]
                      (let [it (->Item i (str "item-" i) (rem (* i 7919) 1000))]
                        (assoc! m (:nombre it) it)))
                    (transient {}) (range n)))
        t1 (System/nanoTime)
        lista (vec (vals m))
        total (reduce + (map :valor lista))
        t2 (System/nanoTime)
        ordenada (doall (ordenar lista))
        t3 (System/nanoTime)
        sb (StringBuilder.)]
    (doseq [[i it] (map-indexed vector (take 50 ordenada))]
      (when (pos? i) (.append sb \,))
      (.append sb "{\"id\":") (.append sb (long (:id it)))
      (.append sb ",\"nombre\":\"") (.append sb ^String (:nombre it))
      (.append sb "\",\"valor\":") (.append sb (long (:valor it))) (.append sb \}))
    (let [t4 (System/nanoTime)]
      (str "{\"total\":" total ",\"mapa\":" (ms t0 t1) ",\"recorrer\":" (ms t1 t2) ",\"ordenar\":" (ms t2 t3)
           ",\"json\":" (ms t3 t4) "}"))))

(defn trabajo [^long n]
  (let [t0 (System/nanoTime)
        m (persistent!
            (reduce (fn [m i]
                      (let [it (->Item i (str "item-" i) (rem (* i 7919) 1000))]
                        (assoc! m (:nombre it) it)))
                    (transient {}) (range n)))
        lista (vals m)
        total (reduce + (map :valor lista))
        ordenada (ordenar lista)
        sb (StringBuilder.)]
    (.append sb "{\"lang\":\"clojure\",\"n\":") (.append sb n)
    (.append sb ",\"total\":") (.append sb (long total)) (.append sb ",\"primeros\":[")
    (doseq [[i it] (map-indexed vector (take 50 ordenada))]
      (when (pos? i) (.append sb \,))
      (.append sb "{\"id\":") (.append sb (long (:id it)))
      (.append sb ",\"nombre\":\"") (.append sb ^String (:nombre it))
      (.append sb "\",\"valor\":") (.append sb (long (:valor it))) (.append sb \}))
    (.append sb "],\"ns\":") (.append sb (- (System/nanoTime) t0)) (.append sb \})
    (.toString sb)))

(defn n-de [q]
  (or (some->> (re-find #"(?:^|&)n=(\d+)" (or q "")) second parse-long) 0))

(defn atender [req]
  (let [n (n-de (:query-string req))]
    (case (:uri req)
      "/suma" {:status 200 :headers {"Content-Type" "application/json"} :body (suma n)}
      "/trabajo" {:status 200 :headers {"Content-Type" "application/json"} :body (trabajo n)}
      "/fases" {:status 200 :headers {"Content-Type" "application/json"} :body (fases n)}
      {:status 404 :body ""})))

(defn -main [& _]
  (let [srv (jetty/run-jetty atender {:port 8080 :join? false})]
    (binding [*out* *err*]
      (println "LISTO_EN_MS" (.getUptime (java.lang.management.ManagementFactory/getRuntimeMXBean))
               "NUCLEOS" (.availableProcessors (Runtime/getRuntime))))
    (.join ^org.eclipse.jetty.server.Server srv)))

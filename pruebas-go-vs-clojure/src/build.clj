(ns build
  (:require [clojure.tools.build.api :as b]))

(def clases "target/classes")
(def base (b/create-basis {:project "deps.edn"}))

(defn uber [_]
  (b/delete {:path "target"})
  (b/copy-dir {:src-dirs ["src"] :target-dir clases})
  ;; AOT: se compila a bytecode al construir, como en producción
  (b/compile-clj {:basis base :ns-compile '[servidor] :class-dir clases})
  (b/uber {:class-dir clases :uber-file "target/servidor.jar" :basis base :main 'servidor}))

# tamanos.py — cuánto ocupa un número en Python (objeto en caja) y una lista de un millón.
import array
import sys
import tracemalloc

print(sys.version.split()[0])
for expr in ["1", "1000", "2**62", "2**64", "1.5", "True", "'a'", "[]"]:
    print(f"sys.getsizeof({expr}) = {sys.getsizeof(eval(expr))}")
N = 1_000_000
tracemalloc.start()
lista = [i + 1000 for i in range(N)]       # +1000: fuera de la caché de enteros pequeños (-5..256)
lista_b = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
tracemalloc.start()
arr = array.array("q", range(1000, 1000 + N))
arr_b = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
print(f"lista de {N} int: {lista_b / 1e6:.1f} MB ({lista_b / N:.1f} bytes por número)")
print(f"array('q') de {N}: {arr_b / 1e6:.1f} MB ({arr_b / N:.1f} bytes por número)")
try:
    import numpy as np
    a = np.arange(1000, 1000 + N, dtype=np.int64)
    print(f"numpy int64 de {N}: {a.nbytes / 1e6:.1f} MB ({a.nbytes / N:.1f} bytes por número)")
except ImportError:
    print("numpy: no instalado en esta imagen")

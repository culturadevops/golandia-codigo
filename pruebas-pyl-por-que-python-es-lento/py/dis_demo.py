# dis_demo.py — qué ejecuta de verdad el intérprete: bytecode, y cómo se especializa al calentarse.
import dis
import sys

from trabajo import trabajo


def suma(a, b):
    return a + b


print(sys.version.split()[0])
print("== dis.dis(suma)")
dis.dis(suma)
print("== el mismo + con tipos distintos (se decide al ejecutar)")
for a, b in [(1, 2), (1.5, 2), ("go", "landia"), ([1], [2])]:
    print(f"suma({a!r}, {b!r}) = {suma(a, b)!r}")
print("== dis.dis(trabajo)")
dis.dis(trabajo)
for _ in range(50):
    trabajo(0, 1000)
print("== dis.dis(trabajo, adaptive=True) tras calentar (el intérprete especializa)")
dis.dis(trabajo, adaptive=True)

# El mismo trabajo de CPU en Python y en Go (go/demos/trabajo.go): sumar i*i % 7 de desde a hasta-1.
def trabajo(desde, hasta):
    s = 0
    for i in range(desde, hasta):
        s += i * i % 7
    return s

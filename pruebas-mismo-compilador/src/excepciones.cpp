// excepciones.cpp — un millón de llamadas que fallan: con código de error y con excepción.
#include <chrono>
#include <cstdio>
#include <stdexcept>

constexpr int LLAMADAS = 1000000;

__attribute__((noinline)) int dividir_codigo(int a, int b, int *res) {
    if (b == 0) return -1;
    *res = a / b;
    return 0;
}

__attribute__((noinline)) int dividir_excepcion(int a, int b) {
    if (b == 0) throw std::runtime_error("division por cero");
    return a / b;
}

template <class F> double medir(F f) {
    auto a = std::chrono::steady_clock::now();
    f();
    auto b = std::chrono::steady_clock::now();
    return std::chrono::duration<double, std::milli>(b - a).count();
}

int main(int argc, char **) {
    volatile int cero = argc - 1;  // vale 0, pero el compilador no lo sabe
    volatile int uno = argc;       // vale 1
    int fallos = 0, res = 0;
    double sin_fallo = medir([&] { for (int i = 0; i < LLAMADAS; i++) res += dividir_excepcion(i, uno); });
    double codigo = medir([&] { for (int i = 0; i < LLAMADAS; i++) if (dividir_codigo(i, cero, &res) != 0) fallos++; });
    double excepcion = medir([&] {
        for (int i = 0; i < LLAMADAS; i++) {
            try { res += dividir_excepcion(i, cero); } catch (const std::runtime_error &) { fallos++; }
        }
    });
    std::printf("sin fallar, misma funcion     %8.1f ms\n", sin_fallo);
    std::printf("fallando, codigo de error     %8.1f ms\n", codigo);
    std::printf("fallando, excepcion lanzada   %8.1f ms\n", excepcion);
    std::printf("fallos contados: %d (res=%d)\n", fallos, res);
    return 0;
}

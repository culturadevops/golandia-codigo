// escribir.cpp — escribir 2 millones de líneas, de tres maneras. Se manda a /dev/null.
#include <chrono>
#include <cstdio>
#include <cstring>
#include <iostream>

constexpr int LINEAS = 2000000;

int main(int argc, char **argv) {
    const char *modo = argc > 1 ? argv[1] : "printf";
    auto a = std::chrono::steady_clock::now();
    if (std::strcmp(modo, "printf") == 0) {
        for (int i = 0; i < LINEAS; i++) std::printf("linea %d\n", i);
    } else if (std::strcmp(modo, "endl") == 0) {
        for (int i = 0; i < LINEAS; i++) std::cout << "linea " << i << std::endl;
    } else {  // "salto": '\n' y sin sincronizar con stdio
        std::ios::sync_with_stdio(false);
        for (int i = 0; i < LINEAS; i++) std::cout << "linea " << i << '\n';
    }
    std::cout.flush();
    std::fflush(stdout);
    auto b = std::chrono::steady_clock::now();
    std::fprintf(stderr, "%-7s %.0f ms\n", modo, std::chrono::duration<double, std::milli>(b - a).count());
    return 0;
}

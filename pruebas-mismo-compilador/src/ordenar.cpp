// ordenar.cpp — los mismos 5 millones de enteros, en std::vector, ordenados con std::sort.
// Con -DCON_QSORT usa qsort, igual que el programa de C, para separar lenguaje y biblioteca.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>

constexpr int N = 5000000;

static int comparar(const void *a, const void *b) {
    int x = *static_cast<const int *>(a), y = *static_cast<const int *>(b);
    return (x > y) - (x < y);
}

int main() {
    std::vector<int> v(N);
    unsigned s = 12345;
    for (int i = 0; i < N; i++) { s = s * 1103515245u + 12345u; v[i] = static_cast<int>(s >> 1); }
    auto a = std::chrono::steady_clock::now();
#ifdef CON_QSORT
    std::qsort(v.data(), v.size(), sizeof(int), comparar);
    const char *nombre = "C++ con qsort  ";
#else
    std::sort(v.begin(), v.end());
    const char *nombre = "C++ std::sort  ";
#endif
    auto b = std::chrono::steady_clock::now();
    double ms = std::chrono::duration<double, std::milli>(b - a).count();
    std::printf("%s v[0]=%d v[mitad]=%d v[fin]=%d  tiempo %.0f ms\n", nombre, v[0], v[N / 2], v[N - 1], ms);
    return 0;
}

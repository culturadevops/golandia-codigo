/* bucle.c — el mismo programa, compilado con opciones distintas.
   Suma 10.000 enteros, 200.000 veces (2.000 millones de sumas), y se cronometra a sí mismo. */
#include <stdio.h>
#include <time.h>

#define N 10000
#define VUELTAS 200000

__attribute__((noinline)) long suma(const int *v, int n) {
    long total = 0;
    for (int i = 0; i < n; i++)
        total += v[i];
    return total;
}

int main(void) {
    static int v[N];
    for (int i = 0; i < N; i++) v[i] = i % 7;
    struct timespec a, b;
    clock_gettime(CLOCK_MONOTONIC, &a);
    long acumulado = 0;
    for (int r = 0; r < VUELTAS; r++) {
        v[r % N] += 1;            /* cambia el arreglo: el compilador no puede reutilizar la suma anterior */
        acumulado += suma(v, N);
    }
    clock_gettime(CLOCK_MONOTONIC, &b);
    double ms = (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) / 1e6;
    printf("resultado %ld  tiempo %.0f ms\n", acumulado, ms);
    return 0;
}

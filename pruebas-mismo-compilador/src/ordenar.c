/* ordenar.c — 5 millones de enteros pseudoaleatorios, ordenados con qsort de la biblioteca de C. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 5000000

static int comparar(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

int main(void) {
    int *v = malloc(N * sizeof *v);
    unsigned s = 12345;
    for (int i = 0; i < N; i++) { s = s * 1103515245u + 12345u; v[i] = (int)(s >> 1); }
    struct timespec a, b;
    clock_gettime(CLOCK_MONOTONIC, &a);
    qsort(v, N, sizeof *v, comparar);
    clock_gettime(CLOCK_MONOTONIC, &b);
    double ms = (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) / 1e6;
    printf("C qsort         v[0]=%d v[mitad]=%d v[fin]=%d  tiempo %.0f ms\n", v[0], v[N / 2], v[N - 1], ms);
    free(v);
    return 0;
}

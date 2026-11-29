/* suma.c — la misma función para gcc y para g++ (es C y también C++ válido). */
long suma(const int *v, int n) {
    long total = 0;
    for (int i = 0; i < n; i++)
        total += v[i];
    return total;
}

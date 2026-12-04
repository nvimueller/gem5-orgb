#include <stdio.h>
#include <stdlib.h>

#define NMAX 200
#define LD 512  /* linhas de 4 KB: forca misses de conflito ao descer pela coluna */

static double A[NMAX][LD];
static double B[NMAX][LD];
static double C[NMAX][LD];

static unsigned int semente = 12345;
static double aleatorio(void) {
    semente = semente * 1103515245u + 12345u;
    return (double)((semente >> 16) & 0x7FFF) / 32768.0;
}

static void preenche(int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            A[i][j] = aleatorio();
            B[i][j] = aleatorio();
            C[i][j] = 0.0;
        }
}

#ifndef ORDEM_IKJ
/* i-j-k: percorre B pela coluna */
static void multiplica(int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double soma = 0.0;
            for (int k = 0; k < n; k++)
                soma += A[i][k] * B[k][j];
            C[i][j] = soma;
        }
}
#else
/* i-k-j: percorre B pela linha */
static void multiplica(int n) {
    for (int i = 0; i < n; i++)
        for (int k = 0; k < n; k++) {
            double a = A[i][k];
            for (int j = 0; j < n; j++)
                C[i][j] += a * B[k][j];
        }
}
#endif

int main(int argc, char *argv[]) {
    int n = 64;
    if (argc > 1)
        n = atoi(argv[1]);
    if (n <= 0 || n > NMAX) {
        printf("Uso: ./matmul [1 <= N <= %d]\n", NMAX);
        return 1;
    }

    preenche(n);
    multiplica(n);

    double checksum = 0.0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            checksum += C[i][j];

#ifdef ORDEM_IKJ
    printf("Ordem: i-k-j\n");
#else
    printf("Ordem: i-j-k\n");
#endif
    printf("N = %d\n", n);
    printf("Checksum: %.6f\n", checksum);
    return 0;
}

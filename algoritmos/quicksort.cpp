#include <iostream>
#include <vector>
#include <cstdlib>
#include <algorithm>

using namespace std;

void quicksort(vector<int>& v, int inicio, int fim) {
    if (inicio >= fim)
        return;

    int pivo = v[(inicio + fim) / 2];
    int i = inicio;
    int j = fim;

    // Separa: menores que o pivo a esquerda, maiores a direita
    while (i <= j) {
        while (v[i] < pivo)
            i++;
        while (v[j] > pivo)
            j--;
        if (i <= j) {
            swap(v[i], v[j]);
            i++;
            j--;
        }
    }

    quicksort(v, inicio, j);
    quicksort(v, i, fim);
}

int main(int argc, char* argv[]) {
    int n = 100000;
    if (argc > 1)
        n = atoi(argv[1]);

    if (n <= 0) {
        cout << "Uso: ./quicksort [N > 0]" << endl;
        return 1;
    }

    // Semente fixa: todas as execucoes ordenam os mesmos numeros
    srand(12345);
    vector<int> v(n);
    for (int k = 0; k < n; k++)
        v[k] = rand();

    quicksort(v, 0, n - 1);

    // Confere se ordenou e calcula um checksum
    // (o checksum tambem impede o compilador de eliminar o trabalho)
    bool ordenado = true;
    unsigned long long checksum = 0;
    for (int k = 0; k < n; k++) {
        if (k > 0 && v[k - 1] > v[k])
            ordenado = false;
        checksum = checksum * 31 + v[k];
    }

    cout << "N = " << n << endl;
    cout << "Ordenado: " << (ordenado ? "sim" : "NAO") << endl;
    cout << "Checksum: " << checksum << endl;

    return 0;
}

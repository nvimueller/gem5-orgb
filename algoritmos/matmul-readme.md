# matmul

Multiplicação de matrizes `double` (C = A × B, N = 64). O `matmul.c` tem duas ordens de laços:

- **i-j-k** (padrão): o laço interno percorre B pela coluna.
- **i-k-j** (com `-DORDEM_IKJ`): o laço interno percorre B pela linha.

As duas versões fazem as mesmas contas e dão o mesmo checksum. Só muda a ordem de acesso à memória.

**O trabalho usa a versão i-j-k** (`matmul_ijk`) em todas as configurações. A i-k-j foi simulada só na configuração Base, como comparação extra.

## Por que este programa

- É o único dos três programas que usa ponto flutuante.
- Cada linha das matrizes ocupa 4 KB (`LD = 512`). Assim, todos os elementos de uma coluna caem no mesmo conjunto da cache L1 de dados (32 kB, 8 vias). Ao descer pela coluna (i-j-k), surgem misses de conflito. Ao andar pela linha (i-k-j), quase não.

## O que os resultados mostraram

- **Ordem dos laços (configuração Base):**

  | Versão | Instruções | IPC | Miss na L1 de dados | Tempo simulado |
  |---|---|---|---|---|
  | i-j-k | 7,28 milhões | 0,388 | 9,8% | 9,37 ms |
  | i-k-j | 9,10 milhões | 1,168 | 2,0% | 3,90 ms |

  A i-k-j executa 25% mais instruções e mesmo assim termina em menos da metade do tempo, porque quase não erra na cache de dados.

- **ULAs de ponto flutuante:** as contas com `double` são compiladas como instruções SSE, que o gem5 classifica como `SimdFloatAdd` e `SimdFloatMult` (cerca de 2,7% das micro-operações cada) e executa na unidade SIMD. A "ULA de ponto flutuante" (`My_FP_ALU`) quase não é usada, por isso os testes que mudam a quantidade dessas ULAs não alteram o matmul.

- **Registradores de ponto flutuante:** também não mudaram o resultado. O programa passa a maior parte do tempo esperando a memória: a fila de instruções enche antes de faltarem registradores.

## Compilar e rodar

O script `testes/rodar_testes.sh` já compila e simula. Para fazer à mão, dentro da pasta `gem5`:

```
gcc matmul.c -o orgb_progs/matmul_ijk -static
gcc matmul.c -o orgb_progs/matmul_ikj -static -DORDEM_IKJ
./gem5 orgb_configs/simulate.py run-benchmark -c orgb_progs/matmul_ijk
```

O `stats.txt` de cada configuração fica salvo como `configs/<config>/matmul_ijk.txt`. O da i-k-j está em `configs/shared base/matmul_ikj.txt`.

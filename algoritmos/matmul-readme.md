# matmul

Multiplicação de matrizes `double` (C = A × B, N = 64), em duas ordens de laços:

- **i-j-k**: o laço interno percorre B pela coluna.
- **i-k-j**: o laço interno percorre B pela linha.

As duas versões fazem as mesmas contas e dão o mesmo checksum. Só muda a ordem de acesso à memória.

## Por que este programa

- Usa ponto flutuante, ao contrário da Máquina de Turing e do quicksort. Por isso reage aos testes de registradores e ULAs de FP.
- Cada linha das matrizes ocupa 4 KB (`LD = 512`). Assim, todos os elementos de uma coluna caem no mesmo conjunto da cache L1 de dados (32 kB, 8 vias). Ao descer pela coluna (i-j-k), surgem misses de conflito. Ao andar pela linha (i-k-j), não.

## Compilar

```
gcc matmul.c -o matmul_ijk -static
gcc matmul.c -o matmul_ikj -static -DORDEM_IKJ
```

## Rodar no gem5

```
./gem5 orgb_configs/simulate.py run-benchmark -c orgb_progs/matmul_ijk
./gem5 orgb_configs/simulate.py run-benchmark -c orgb_progs/matmul_ikj
```

Para cada configuração, salvar `m5out/stats.txt` na pasta dela como `matmul_ijk.txt` e `matmul_ikj.txt`.

## O que observar

- `system.cpu.ipc`
- `sim_seconds`
- `system.cpu.dcache.overall_miss_rate::total`

A i-k-j executa mais instruções (cerca de 9,4 milhões contra 7,6 milhões), então compare as duas versões principalmente pelo IPC e pela taxa de miss da cache de dados.

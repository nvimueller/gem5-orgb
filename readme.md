# Mudança de Parâmetros de Benchmarks

## Benchmark Base (Configuração Fixa)

O benchmark base possui três características alteradas em relação à máquina original fornecida com a máquina virtual. Ele também deve ser simulado para servir de referência nos gráficos:

* **Branch Predictor:** alterado de `Tournament` para `Local`.

* **Número de Reorder Buffers:** mudado de `1` para `2`.

* **Write Back Width:** mudado de `2` para `4`.

## Parâmetros escolhidos para testes subsequentes

É necessário escolher outros parâmetros para variação, com três valores cada, totalizando nove testes (mais o benchmark base = 10 simulações por programa). Os parâmetros escolhidos foram os seguintes:

* Tamanho e Associatividade da cache L1 de instruções.

* Número de Registradores Inteiros e de Ponto Flutuante.

* Quantidade de ULAs de Inteiros e Ponto Flutuante.

> **Justificativa:** É necessário justificar as escolhas dos parâmetros escolhidos e qual seria o resultado esperado na apresentação. Aumentar a cache de instruções em si diminuiria cache-misses de instruções, e experimentar com valores diferentes de associação afeta os misses de conflito. Aumentar o número de registradores favorece programas com várias operações sucessivas e paralelas. Alterar os tamanhos das ULAs nos permite identificar o quanto adicionar ou retirar unidades funcionais vai influenciar o paralelismo dos programas, e consequentemente seu tempo de execução. 

### Mudanças na Cache L1 de Instruções

* **Teste 1:** Tamanho: `64kB`; Associatividade: `8`

* **Teste 2:** Tamanho: `32kB`; Associatividade: `16`

* **Teste 3:** Tamanho: `64kB`; Associatividade: `16`

### Mudanças no Número de Registradores

* **Teste 1:** Registradores Inteiros: `192`; Registradores Ponto Flutuante: `96`

* **Teste 2:** Registradores Inteiros: `96`; Registradores Ponto Flutuante: `192`

* **Teste 3:** Registradores Inteiros: `192`; Registradores Ponto Flutuante: `192`

### Mudanças no Número de ULAs

* **Teste 1:** ULA Inteiros: `4`; ULA Ponto Flutuante: `1`

* **Teste 2:** ULA Inteiros: `2`; ULA Ponto Flutuante: `2`

* **Teste 3:** ULA Inteiros: `1`; ULA Ponto Flutuante: `2`

## Programas (benchmarks)

O código fica em `algoritmos/`. Os três programas usados no trabalho são:

* **mt** (`mt.c`): Máquina de Turing. Muitos desvios condicionais e pouca memória. O preditor de desvios erra cerca de 8% das previsões.

* **quicksort** (`quicksort.cpp`): ordena 100.000 inteiros aleatórios (semente fixa). É o maior dos três (cerca de 114 milhões de instruções). Tem muitas comparações e trocas, e o preditor erra cerca de 4%.

* **matmul_ijk** (`matmul.c`): multiplicação de matrizes `double` 64×64 na ordem i-j-k. É o único que usa ponto flutuante e tem a maior taxa de miss na cache de dados (cerca de 9,8%).

A versão i-k-j da multiplicação (`matmul_ikj`) foi simulada **só na configuração Base**, como comparação extra de acesso à memória. Ela não entra nos gráficos. Veja `algoritmos/matmul-readme.md`.

## Estrutura do repositório

```
algoritmos/                    código-fonte dos programas
configs/
  original - do not run/       configuração original da VM (só referência)
  shared base/                 configuração Base
  cache1..3, reg1..3, alu1..3/ os 9 testes
    basic_caches.py            arquivos de configuração do gem5
    MyO3CPU.py
    <programa>.txt             stats.txt do gem5 para aquele programa
    <programa>.log             saída do terminal da simulação
testes/
  rodar_testes.sh              roda as simulações (na VM)
  extrair_resultados.py        gera tabelas e gráficos
resultados/
  resultados.csv               métricas de cada (configuração, programa)
  medias_ipc.csv               média do IPC dos programas por configuração
  graficos/                    gráficos de IPC e tempo por parâmetro
```

## Como rodar os testes

Os testes rodam na máquina virtual da disciplina (usuário e senha `orgb`).

1. Clone o repositório na VM (enquanto os scripts não estiverem na `main`, acrescente `-b testes-gem5`):

   ```
   cd ~
   git clone https://github.com/nvimueller/gem5-orgb.git
   ```

2. A partir da pasta do gem5, rode o script passando os programas:

   ```
   cd ~/gem5
   bash ~/gem5-orgb/testes/rodar_testes.sh mt quicksort matmul_ijk
   ```

   O script compila os programas estaticamente em `orgb_progs/`, confere a saída de cada um fora do simulador e, para cada uma das 10 configurações, copia `basic_caches.py` e `MyO3CPU.py` para `orgb_configs/systems/` e roda o gem5. O `stats.txt` é salvo como `configs/<config>/<programa>.txt` e a saída do terminal como `configs/<config>/<programa>.log`. No fim, os arquivos originais de `orgb_configs` são restaurados.

   * Simulações que já têm resultado são puladas. Se o script for interrompido, basta rodar o mesmo comando de novo.
   * `SO_BASE=1` roda só a configuração Base, útil para medir o tempo antes de rodar tudo.
   * `REFAZER=1` simula de novo mesmo o que já existe.

   Como referência, cada configuração levou de 6 a 14 minutos para o quicksort, até 1 minuto e pouco para o matmul e cerca de 2 minutos para a Máquina de Turing.

3. Gere as tabelas e os gráficos:

   ```
   python3 ~/gem5-orgb/testes/extrair_resultados.py --programas mt quicksort matmul_ijk
   ```

   As tabelas vão para `resultados/`, e a média do IPC por configuração também aparece no terminal. Os gráficos (`resultados/graficos/`) precisam do matplotlib. Na VM: `sudo apt install python3-matplotlib`. No Windows: `pip install matplotlib`. Sem ele, o script gera só as tabelas.

### Rodar uma simulação manualmente

1. Compile o programa estaticamente em `orgb_progs/` (dentro da pasta `gem5`):

   ```
   gcc programa.c -o programa -static
   ```

2. Copie `basic_caches.py` e `MyO3CPU.py` da pasta da configuração desejada para `orgb_configs/systems/caches/` e `orgb_configs/systems/cpus/`, respectivamente.

3. Na raiz da pasta `gem5`:

   ```
   ./gem5 orgb_configs/simulate.py run-benchmark -c orgb_progs/programa
   ```

4. Copie `m5out/stats.txt` para a pasta da configuração como `<programa>.txt` (ex.: `configs/alu1/quicksort.txt`).

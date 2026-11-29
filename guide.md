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

### Mudanças na Cache L1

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

## Como rodar os Benchmarks

1. Copie o seu algoritmo para a pasta `orgb_progs` (dentro da pasta `gem5` da máquina virtual) e o compile estaticamente:

   ```
   gcc programa.c -o programa -static
   
   ```

2. Para cada uma das dez configurações diferentes de máquina (a **Base** + os **9 testes**), substitua os seguintes arquivos pelos correspondentes de cada configuração:

   * `orgb_configs/systems/caches/basic_caches.py`

   * `orgb_configs/systems/cpus/MyO3CPU.py`

3. Volte para a raiz da pasta `gem5` e rode a simulação (substituindo `hello` pelo nome do seu executável):

   ```
   ./gem5 orgb_configs/simulate.py run-benchmark -c orgb_progs/hello
   
   ```

4. Ao finalizar a execução, um novo arquivo `stats.txt` estará disponível na pasta `m5out` contendo as informações do benchmark. Para cada rodada, salve esse arquivo dentro da pasta correspondente àquela configuração e renomeie-o com o nome do seu programa (ex: `stats_hello.txt`).

#!/usr/bin/env bash
# =====================================================================
# Roda os benchmarks em todas as configuracoes (Base + 9 testes).
#
# Uso (dentro da maquina virtual, a partir da RAIZ da pasta do gem5):
#
#     bash /caminho/para/gem5-orgb/testes/rodar_testes.sh
#     bash /caminho/para/gem5-orgb/testes/rodar_testes.sh quicksort
#     bash /caminho/para/gem5-orgb/testes/rodar_testes.sh matmul_ijk matmul_ikj
#
# Sem argumentos, roda: quicksort matmul_ijk matmul_ikj
# (a Maquina de Turing, "mt", ja foi simulada; passe "mt" para refazer).
#
# Para rodar so a Base (medir o tempo antes de tudo):
#     SO_BASE=1 bash .../rodar_testes.sh
#
# Para cada configuracao, o script:
#   1. copia basic_caches.py e MyO3CPU.py para orgb_configs/systems/...
#   2. roda o gem5 com o programa
#   3. salva m5out/stats.txt em configs/<config>/<programa>.txt
#      e a saida do terminal em configs/<config>/<programa>.log
#
# Simulacoes que ja tem resultado sao puladas, entao da para
# interromper (Ctrl+C) e rodar de novo depois. Para refazer tudo:
#     REFAZER=1 bash .../rodar_testes.sh
#
# No fim (ou se for interrompido), os arquivos originais do
# orgb_configs sao restaurados.
# =====================================================================
set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GEM5="$(pwd)"
REFAZER="${REFAZER:-0}"

CONFIGS=("shared base" cache1 cache2 cache3 reg1 reg2 reg3 alu1 alu2 alu3)

# SO_BASE=1 roda so a configuracao Base (bom para medir quanto tempo
# cada programa leva antes de disparar as 10 configuracoes)
if [ "${SO_BASE:-0}" = "1" ]; then
    CONFIGS=("shared base")
fi

if [ $# -eq 0 ]; then
    set -- quicksort matmul_ijk matmul_ikj
fi
PROGRAMAS=("$@")

DEST_CACHE="$GEM5/orgb_configs/systems/caches/basic_caches.py"
DEST_CPU="$GEM5/orgb_configs/systems/cpus/MyO3CPU.py"

# ---------------------------------------------------------------------
# Conferencias
# ---------------------------------------------------------------------
if [ ! -x "$GEM5/gem5" ] || [ ! -f "$DEST_CACHE" ] || [ ! -f "$DEST_CPU" ]; then
    echo "ERRO: rode este script a partir da raiz da pasta do gem5"
    echo "      (onde ficam ./gem5, orgb_configs/ e orgb_progs/)."
    exit 1
fi
mkdir -p "$GEM5/orgb_progs"

# ---------------------------------------------------------------------
# Guarda os arquivos originais e restaura no final
# ---------------------------------------------------------------------
BACKUP="$GEM5/orgb_configs/.backup_original"
if [ ! -d "$BACKUP" ]; then
    mkdir -p "$BACKUP"
    cp "$DEST_CACHE" "$BACKUP/basic_caches.py"
    cp "$DEST_CPU" "$BACKUP/MyO3CPU.py"
fi
restaura() {
    cp "$BACKUP/basic_caches.py" "$DEST_CACHE"
    cp "$BACKUP/MyO3CPU.py" "$DEST_CPU"
    echo ">> Arquivos originais de orgb_configs restaurados."
}
trap restaura EXIT

# ---------------------------------------------------------------------
# Compila os programas (estaticamente, como pede o gem5)
# ---------------------------------------------------------------------
compila() {
    local p="$1" src="$REPO/algoritmos"
    case "$p" in
        quicksort)  g++ "$src/quicksort.cpp" -o "$GEM5/orgb_progs/quicksort" -static ;;
        matmul_ijk) gcc "$src/matmul.c" -o "$GEM5/orgb_progs/matmul_ijk" -static ;;
        matmul_ikj) gcc "$src/matmul.c" -o "$GEM5/orgb_progs/matmul_ikj" -static -DORDEM_IKJ ;;
        mt)         gcc "$src/mt.c" -o "$GEM5/orgb_progs/mt" -static ;;
        *) echo "ERRO: programa desconhecido: $p"; exit 1 ;;
    esac
}

for p in "${PROGRAMAS[@]}"; do
    echo ">> Compilando $p"
    compila "$p" || { echo "ERRO ao compilar $p"; exit 1; }
done

# Confere a saida de cada programa antes de simular
# (se o programa estiver errado, nao adianta gastar horas no gem5)
for p in "${PROGRAMAS[@]}"; do
    echo ">> Teste rapido de $p (fora do simulador):"
    "$GEM5/orgb_progs/$p" | sed 's/^/     /' | tail -n 3
done

# ---------------------------------------------------------------------
# Simulacoes
# ---------------------------------------------------------------------
total=$(( ${#CONFIGS[@]} * ${#PROGRAMAS[@]} ))
n=0
inicio_geral=$(date +%s)

for cfg in "${CONFIGS[@]}"; do
    dir="$REPO/configs/$cfg"
    cp "$dir/basic_caches.py" "$DEST_CACHE"
    cp "$dir/MyO3CPU.py" "$DEST_CPU"
    # Remove \r caso os arquivos tenham vindo do Windows (CRLF)
    sed -i 's/\r$//' "$DEST_CACHE" "$DEST_CPU"

    for p in "${PROGRAMAS[@]}"; do
        n=$((n + 1))
        saida="$dir/$p.txt"
        if [ -s "$saida" ] && [ "$REFAZER" != "1" ]; then
            echo "[$n/$total] $cfg / $p: ja existe, pulando"
            continue
        fi

        echo "[$n/$total] $cfg / $p: simulando... ($(date +%H:%M))"
        rm -f "$GEM5/m5out/stats.txt"
        t0=$(date +%s)
        ( cd "$GEM5" && ./gem5 orgb_configs/simulate.py run-benchmark -c "orgb_progs/$p" ) \
            > "$dir/$p.log" 2>&1
        t1=$(date +%s)

        if [ ! -s "$GEM5/m5out/stats.txt" ]; then
            echo "    ERRO: o gem5 nao gerou stats.txt. Veja $dir/$p.log"
            continue
        fi
        cp "$GEM5/m5out/stats.txt" "$saida"

        ipc=$(grep -m1 '^system.cpu.ipc ' "$saida" | awk '{print $2}')
        seg=$(grep -m1 '^sim_seconds ' "$saida" | awk '{print $2}')
        echo "    ok em $((t1 - t0)) s  |  IPC = $ipc  |  sim_seconds = $seg"
    done
done

echo ">> Fim. Tempo total: $(( ($(date +%s) - inicio_geral) / 60 )) min"
echo ">> Agora rode:  python3 $REPO/testes/extrair_resultados.py"

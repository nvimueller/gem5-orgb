#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Junta os stats.txt de todas as configuracoes e gera tabelas e graficos.

Uso (de qualquer pasta):
    python3 testes/extrair_resultados.py
    python3 testes/extrair_resultados.py --programas mt quicksort matmul_ijk

Le:     configs/<config>/<programa>.txt   (stats.txt do gem5, renomeado)
Gera:   resultados/resultados.csv      uma linha por (config, programa)
        resultados/medias_ipc.csv      media do IPC dos programas por config
        resultados/graficos/*.png      6 graficos pedidos + tempo relativo

Os graficos precisam do matplotlib. Sem ele, o script gera so as tabelas.
"""
import argparse
import csv
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIGS_DIR = os.path.join(RAIZ, "configs")
SAIDA_DIR = os.path.join(RAIZ, "resultados")

BASE = "shared base"

# Parametro -> lista de (pasta, rotulo no eixo X). O primeiro ponto e a Base.
PARAMETROS = {
    "cache": {
        "titulo": "Cache L1 de instruções (tamanho / associatividade)",
        "niveis": [(BASE, "Base\n32kB / 8 vias"),
                   ("cache1", "T1\n64kB / 8 vias"),
                   ("cache2", "T2\n32kB / 16 vias"),
                   ("cache3", "T3\n64kB / 16 vias")],
    },
    "reg": {
        "titulo": "Registradores físicos (inteiros / ponto flutuante)",
        "niveis": [(BASE, "Base\n96 / 96"),
                   ("reg1", "T1\n192 / 96"),
                   ("reg2", "T2\n96 / 192"),
                   ("reg3", "T3\n192 / 192")],
    },
    "alu": {
        "titulo": "ULAs (inteiros / ponto flutuante)",
        "niveis": [(BASE, "Base\n2 / 1"),
                   ("alu1", "T1\n4 / 1"),
                   ("alu2", "T2\n2 / 2"),
                   ("alu3", "T3\n1 / 2")],
    },
}

TODAS_CONFIGS = [BASE, "cache1", "cache2", "cache3",
                 "reg1", "reg2", "reg3", "alu1", "alu2", "alu3"]

# Estatisticas copiadas direto do stats.txt
STATS = {
    "sim_seconds": "sim_seconds",
    "sim_insts": "sim_insts",
    "sim_ops": "sim_ops",
    "ciclos": "system.cpu.numCycles",
    "ipc": "system.cpu.ipc",
    "icache_miss": "system.cpu.icache.overall_miss_rate::total",
    "dcache_miss": "system.cpu.dcache.overall_miss_rate::total",
    "l2_miss": "system.l2cache.overall_miss_rate::total",
    "l3_miss": "system.l3cache.overall_miss_rate::total",
    "branches": "system.cpu.commit.branches",
    "cond_previstos": "system.cpu.branchPred.condPredicted",
    "cond_errados": "system.cpu.branchPred.condIncorrect",
}
# Classes de instrucao (micro-ops) completadas
CLASSES = ["IntAlu", "IntMult", "IntDiv", "FloatAdd", "FloatMult",
           "SimdFloatAdd", "SimdFloatMult", "SimdFloatAlu", "SimdFloatCvt",
           "MemRead", "MemWrite", "FloatMemRead", "FloatMemWrite"]


def le_stats(caminho):
    """Le o primeiro bloco de estatisticas de um stats.txt do gem5."""
    valores = {}
    with open(caminho, encoding="utf-8", errors="replace") as f:
        for linha in f:
            if "End Simulation Statistics" in linha:
                break
            partes = linha.split()
            if len(partes) < 2:
                continue
            try:
                valores[partes[0]] = float(partes[1])
            except ValueError:
                pass
    linha = {}
    for nome, chave in STATS.items():
        linha[nome] = valores.get(chave)
    if linha["cond_previstos"] and linha["cond_errados"] is not None:
        linha["erro_preditor"] = linha["cond_errados"] / linha["cond_previstos"]
    else:
        linha["erro_preditor"] = None
    total_ops = valores.get("system.cpu.commit.op_class_0::total") or linha["sim_ops"]
    for c in CLASSES:
        v = valores.get("system.cpu.commit.op_class_0::" + c)
        linha["pct_" + c] = (100.0 * v / total_ops) if (v is not None and total_ops) else None
    return linha


def descobre_programas():
    progs = set()
    for cfg in TODAS_CONFIGS:
        d = os.path.join(CONFIGS_DIR, cfg)
        if os.path.isdir(d):
            for nome in os.listdir(d):
                if nome.endswith(".txt"):
                    progs.add(nome[:-4])
    ordem = ["mt", "quicksort", "matmul_ijk", "matmul_ikj"]
    return sorted(progs, key=lambda p: (ordem.index(p) if p in ordem else 99, p))


def fmt(v, casas=4):
    return "" if v is None else ("%.*f" % (casas, v))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--programas", nargs="+",
                    help="programas a incluir (padrao: todos encontrados)")
    args = ap.parse_args()

    programas = args.programas or descobre_programas()
    if not programas:
        sys.exit("Nenhum resultado encontrado em " + CONFIGS_DIR)

    # ---- Le tudo -------------------------------------------------------
    dados = {}      # (config, programa) -> dict
    faltando = []
    for cfg in TODAS_CONFIGS:
        for p in programas:
            arq = os.path.join(CONFIGS_DIR, cfg, p + ".txt")
            if os.path.isfile(arq):
                dados[(cfg, p)] = le_stats(arq)
            else:
                faltando.append("%s/%s" % (cfg, p))
    if faltando:
        print("Aviso: faltam %d resultados: %s" % (len(faltando), ", ".join(faltando)))

    os.makedirs(SAIDA_DIR, exist_ok=True)

    # ---- resultados.csv ------------------------------------------------
    colunas = (["config", "programa"] + list(STATS.keys()) + ["erro_preditor"]
               + ["pct_" + c for c in CLASSES])
    with open(os.path.join(SAIDA_DIR, "resultados.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(colunas)
        for cfg in TODAS_CONFIGS:
            for p in programas:
                d = dados.get((cfg, p))
                if d is None:
                    continue
                w.writerow([cfg, p] + [("" if d.get(c) is None else repr(d[c])) for c in colunas[2:]])

    # ---- medias_ipc.csv + resumo no terminal ---------------------------
    print()
    print("%-12s" % "config" + "".join("%13s" % p for p in programas)
          + "%11s%10s" % ("media IPC", "vs Base"))
    media_base = None
    linhas_media = []
    for cfg in TODAS_CONFIGS:
        ipcs = [dados[(cfg, p)]["ipc"] for p in programas if (cfg, p) in dados]
        media = sum(ipcs) / len(ipcs) if len(ipcs) == len(programas) else None
        if cfg == BASE:
            media_base = media
        var = (100.0 * (media / media_base - 1)) if (media and media_base) else None
        linhas_media.append([cfg] + [fmt(dados.get((cfg, p), {}).get("ipc")) for p in programas]
                            + [fmt(media), fmt(var, 2)])
        print("%-12s" % cfg
              + "".join("%13s" % fmt(dados.get((cfg, p), {}).get("ipc")) for p in programas)
              + "%11s%9s%%" % (fmt(media), fmt(var, 2)))
    with open(os.path.join(SAIDA_DIR, "medias_ipc.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["config"] + ["ipc_" + p for p in programas] + ["media_ipc", "variacao_vs_base_pct"])
        w.writerows(linhas_media)

    print("\nTabelas salvas em", SAIDA_DIR)

    # ---- Graficos ------------------------------------------------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib nao encontrado: graficos nao gerados "
              "(instale com: pip3 install matplotlib)")
        return

    graf_dir = os.path.join(SAIDA_DIR, "graficos")
    os.makedirs(graf_dir, exist_ok=True)

    # Paleta categorica em ordem fixa (cor segue o programa, nunca a posicao)
    CORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
    MARCAS = ["o", "s", "^", "D", "v", "P"]
    estilo = {p: (CORES[i % len(CORES)], MARCAS[i % len(MARCAS)])
              for i, p in enumerate(descobre_programas())}
    TEXTO, TEXTO2, GRADE = "#191919", "#666666", "#e6e6e6"

    def grafico(param, metrica, ylabel, arquivo, transforma=None, titulo_extra=""):
        info = PARAMETROS[param]
        xs = list(range(len(info["niveis"])))
        fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
        finais = []
        for p in programas:
            ys = []
            for cfg, _ in info["niveis"]:
                d = dados.get((cfg, p))
                v = d.get(metrica) if d else None
                if v is not None and transforma:
                    base = dados.get((BASE, p), {}).get(metrica)
                    v = transforma(v, base)
                ys.append(v)
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            if not pts:
                continue
            cor, marca = estilo[p]
            ax.plot([a for a, _ in pts], [b for _, b in pts], color=cor, linewidth=2,
                    marker=marca, markersize=7, markeredgecolor="white",
                    markeredgewidth=1.5, label=p, zorder=3)
            finais.append([pts[-1][1], p])

        ax.set_xticks(xs)
        ax.set_xticklabels([r for _, r in info["niveis"]], fontsize=9, color=TEXTO)
        ax.set_xlim(-0.3, len(xs) - 1 + 0.9)
        ax.set_ylabel(ylabel, color=TEXTO2)
        ax.set_title(info["titulo"] + titulo_extra, fontsize=11, color=TEXTO, loc="left")
        ax.grid(axis="y", color=GRADE, linewidth=0.8)
        ax.set_axisbelow(True)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_color("#bbbbbb")
        ax.tick_params(colors=TEXTO2)

        # Rotulo direto no fim de cada linha, afastando rotulos sobrepostos
        lo, hi = ax.get_ylim()
        passo = (hi - lo) * 0.06
        finais.sort()
        for i in range(1, len(finais)):
            if finais[i][0] - finais[i - 1][0] < passo:
                finais[i][0] = finais[i - 1][0] + passo
        for y, p in finais:
            ax.annotate(p, xy=(len(xs) - 1, y), xytext=(10, 0), textcoords="offset points",
                        va="center", fontsize=9, color=TEXTO)

        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=len(programas),
                  frameon=False, fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(graf_dir, arquivo))
        plt.close(fig)

    for param in PARAMETROS:
        grafico(param, "ipc", "IPC", "%s_ipc.png" % param)
        grafico(param, "sim_seconds", "Tempo de execução (ms)", "%s_tempo.png" % param,
                transforma=lambda v, b: v * 1000.0)
        grafico(param, "sim_seconds", "Tempo em relação à Base (%)",
                "%s_tempo_relativo.png" % param,
                transforma=lambda v, b: (100.0 * v / b) if b else None,
                titulo_extra=" (tempo relativo)")
    print("Gráficos salvos em", graf_dir)


if __name__ == "__main__":
    main()

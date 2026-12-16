"""CLI do ARA 118 · Acessibilidade do Zero."""
import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 118 · Acessibilidade do Zero — produtos que incluem todos.

Uso: ara118 <comando> [opções]

Comandos:
  demo                          auditoria offline de um site fictício
  auditar ARQUIVO.json          audita pares de cor, alvos e fonte
  contraste #TEXTO #FUNDO       razão WCAG de um par de cores
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             laboratório web em 127.0.0.1:1180
  --version / --help

Tudo local: nenhuma cor ou auditoria sai desta máquina.
"""


def _relatorio(auditoria, titulo):
    linhas = [titulo, auditoria["resumo"], "", "Pares de cor:"]
    for p in auditoria["pares"]:
        linhas.append(f"  {p['nome']:<22} {p['texto']} sobre {p['fundo']} · "
                      f"{p['contraste']}:1 · {p['nivel']}")
    linhas.append("Alvos de toque:")
    for a in auditoria["alvos"]:
        linhas.append(f"  {a['nome']:<22} {a['largura_px']:.0f}×{a['altura_px']:.0f}px"
                      f" · {a['veredito']}")
    linhas.append(f"Fonte base: {auditoria['fonte_base_px']:.0f}px "
                  f"({'ok' if auditoria['fonte_ok'] else 'pequena demais'})")
    if auditoria["problemas"]:
        linhas.append("")
        linhas.append("Para corrigir:")
        linhas += [f"  - {p}" for p in auditoria["problemas"]]
    return "\n".join(linhas)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara118 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara118 {comando}")
    try:
        if comando == "demo":
            p.add_argument("--json", action="store_true")
            a = p.parse_args(resto)
            demo = core.demo()
            if a.json:
                print(json.dumps({"ok": True, "demo": demo},
                                 ensure_ascii=False, indent=2))
            else:
                print(_relatorio(demo["auditoria"],
                                 f"ARA 118 · Acessibilidade do Zero — demo offline "
                                 f"({demo['data_referencia']})\nSite: {demo['site']}"))
        elif comando == "auditar":
            p.add_argument("arquivo")
            p.add_argument("--json", action="store_true")
            a = p.parse_args(resto)
            dados = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            auditoria = core.auditar(dados)
            if a.json:
                print(json.dumps({"ok": True, "auditoria": auditoria},
                                 ensure_ascii=False, indent=2))
            else:
                print(_relatorio(auditoria, f"Auditoria de {a.arquivo}"))
        elif comando == "contraste":
            p.add_argument("texto")
            p.add_argument("fundo")
            p.add_argument("--grande", action="store_true")
            a = p.parse_args(resto)
            razao = core.contraste(a.texto, a.fundo)
            nivel = core.nivel_contraste(razao, a.grande)
            print(f"{a.texto} sobre {a.fundo}: {razao}:1 · {nivel}"
                  f"{' (texto grande)' if a.grande else ''}")
            correcao = core.sugerir_correcao(a.texto, a.fundo)
            if correcao:
                print(f"Sugestão para AA: texto {correcao['cor']} "
                      f"({correcao['contraste']}:1, {correcao['direcao']})")
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=core.PORTA)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroAcessibilidade, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0

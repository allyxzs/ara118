"""Núcleo do ARA 118 · Acessibilidade do Zero.

Fundamentos para criar produtos que incluem todos, com contas de
verdade: contraste WCAG (razão de luminância), tamanhos mínimos de
alvo de toque, escala de fonte e uma auditoria simples com nota e
correções sugeridas. Tudo local, só biblioteca padrão.
"""
import re

VERSAO = "1.0.0"
AGENTE = "ara118"
PORTA = 1180
DATA_REFERENCIA = "2026-12-16"

# Metas WCAG 2.x: AA texto normal 4.5, AA texto grande 3.0,
# AAA texto normal 7.0, AAA texto grande 4.5.
META_AA_NORMAL = 4.5
META_AA_GRANDE = 3.0
META_AAA_NORMAL = 7.0
META_AAA_GRANDE = 4.5
# Alvo de toque confortável: 44px (Apple HIG) / 48dp (Material).
ALVO_MINIMO_PX = 44
ALVO_IDEAL_PX = 48
FONTE_BASE_MINIMA_PX = 16

_HEX = re.compile(r"^#?[0-9a-fA-F]{6}$")


class ErroAcessibilidade(ValueError):
    pass


def _rgb(cor):
    if not isinstance(cor, str) or not _HEX.match(cor.strip()):
        raise ErroAcessibilidade(f"cor inválida: {cor!r} (use #RRGGBB)")
    h = cor.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


def luminancia(cor):
    """Luminância relativa WCAG (0 = preto, 1 = branco)."""
    def canal(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(cor)
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(texto, fundo):
    """Razão de contraste WCAG entre duas cores (1.0 a 21.0)."""
    l1, l2 = luminancia(texto), luminancia(fundo)
    claro, escuro = max(l1, l2), min(l1, l2)
    return round((claro + 0.05) / (escuro + 0.05), 2)


def nivel_contraste(razao, grande=False):
    meta_aaa = META_AAA_GRANDE if grande else META_AAA_NORMAL
    meta_aa = META_AA_GRANDE if grande else META_AA_NORMAL
    if razao >= meta_aaa:
        return "AAA"
    if razao >= meta_aa:
        return "AA"
    return "reprovado"


def sugerir_correcao(texto, fundo, meta=META_AA_NORMAL):
    """Ajusta a cor do texto (escurece ou clareia) até atingir a meta.

    Devolve a cor corrigida mais próxima da original, ou None se já
    passa. Mistura em direção ao preto ou ao branco, o que estiver
    mais perto de resolver.
    """
    if contraste(texto, fundo) >= meta:
        return None
    base = _rgb(texto)
    for destino in ((0, 0, 0), (255, 255, 255)):
        for passo in range(1, 101):
            t = passo / 100.0
            mistura = tuple(base[i] + (destino[i] - base[i]) * t for i in range(3))
            cor = _hex(mistura)
            if contraste(cor, fundo) >= meta:
                return {"cor": cor, "contraste": contraste(cor, fundo),
                        "direcao": "escurecer" if destino == (0, 0, 0) else "clarear"}
    return None  # inalcançável na prática: preto/branco sempre resolvem


def avaliar_par(par):
    if not isinstance(par, dict):
        raise ErroAcessibilidade("cada par precisa ser um objeto {nome, texto, fundo}")
    nome = str(par.get("nome", "sem nome"))
    texto, fundo = par.get("texto"), par.get("fundo")
    grande = bool(par.get("grande", False))
    razao = contraste(texto, fundo)
    nivel = nivel_contraste(razao, grande)
    meta = META_AA_GRANDE if grande else META_AA_NORMAL
    resultado = {
        "nome": nome, "texto": _hex(_rgb(texto)), "fundo": _hex(_rgb(fundo)),
        "grande": grande, "contraste": razao, "nivel": nivel,
        "meta_aa": meta, "aprovado": nivel != "reprovado",
    }
    if not resultado["aprovado"]:
        resultado["correcao"] = sugerir_correcao(texto, fundo, meta)
    return resultado


def avaliar_alvo(alvo):
    if not isinstance(alvo, dict):
        raise ErroAcessibilidade("cada alvo precisa ser {nome, largura_px, altura_px}")
    nome = str(alvo.get("nome", "sem nome"))
    try:
        largura = float(alvo["largura_px"])
        altura = float(alvo["altura_px"])
    except (KeyError, TypeError, ValueError):
        raise ErroAcessibilidade(f"alvo {nome!r} sem largura_px/altura_px numéricos")
    menor = min(largura, altura)
    if menor >= ALVO_IDEAL_PX:
        veredito = "ideal"
    elif menor >= ALVO_MINIMO_PX:
        veredito = "mínimo aceitável"
    else:
        veredito = "pequeno demais"
    return {"nome": nome, "largura_px": largura, "altura_px": altura,
            "menor_lado_px": menor, "veredito": veredito,
            "aprovado": menor >= ALVO_MINIMO_PX}


def auditar(dados):
    """Auditoria completa: pares de cor, alvos de toque e fonte base."""
    if not isinstance(dados, dict):
        raise ErroAcessibilidade("a auditoria precisa ser um objeto JSON")
    pares = [avaliar_par(p) for p in dados.get("pares", [])]
    alvos = [avaliar_alvo(a) for a in dados.get("alvos", [])]
    fonte = dados.get("fonte_base_px", FONTE_BASE_MINIMA_PX)
    try:
        fonte = float(fonte)
    except (TypeError, ValueError):
        raise ErroAcessibilidade("fonte_base_px precisa ser número")

    problemas = []
    for p in pares:
        if not p["aprovado"]:
            c = p.get("correcao") or {}
            problemas.append(
                f"Contraste {p['contraste']}:1 em “{p['nome']}” (meta AA "
                f"{p['meta_aa']}:1). Sugestão: texto {c.get('cor', '?')} "
                f"({c.get('contraste', '?')}:1).")
    for a in alvos:
        if not a["aprovado"]:
            problemas.append(
                f"Alvo “{a['nome']}” tem {a['menor_lado_px']:.0f}px no menor "
                f"lado; o mínimo confortável é {ALVO_MINIMO_PX}px.")
    fonte_ok = fonte >= FONTE_BASE_MINIMA_PX
    if not fonte_ok:
        problemas.append(
            f"Fonte base de {fonte:.0f}px é pequena para leitura; "
            f"use pelo menos {FONTE_BASE_MINIMA_PX}px.")

    total_itens = len(pares) + len(alvos) + 1
    aprovados = (sum(1 for p in pares if p["aprovado"])
                 + sum(1 for a in alvos if a["aprovado"])
                 + (1 if fonte_ok else 0))
    nota = round(100 * aprovados / total_itens) if total_itens else 100
    return {
        "pares": pares, "alvos": alvos,
        "fonte_base_px": fonte, "fonte_ok": fonte_ok,
        "nota": nota, "problemas": problemas,
        "resumo": (f"Nota {nota}/100: {aprovados} de {total_itens} itens "
                   f"aprovados, {len(problemas)} problema(s) para corrigir."),
    }


def demo_dados():
    return {
        "site": "Loja Exemplo (fictícia)",
        "pares": [
            {"nome": "Texto principal", "texto": "#1F2937", "fundo": "#FFFFFF"},
            {"nome": "Texto secundário", "texto": "#9CA3AF", "fundo": "#FFFFFF"},
            {"nome": "Botão comprar", "texto": "#FFFFFF", "fundo": "#2563EB"},
            {"nome": "Preço em destaque", "texto": "#F59E0B", "fundo": "#FFFFFF",
             "grande": True},
            {"nome": "Rodapé", "texto": "#6B7280", "fundo": "#111827"},
        ],
        "alvos": [
            {"nome": "Botão comprar", "largura_px": 160, "altura_px": 48},
            {"nome": "Ícone de busca", "largura_px": 32, "altura_px": 32},
            {"nome": "Link do menu", "largura_px": 90, "altura_px": 44},
        ],
        "fonte_base_px": 15,
    }


def demo():
    dados = demo_dados()
    resultado = auditar(dados)
    return {"agente": AGENTE, "data_referencia": DATA_REFERENCIA,
            "site": dados["site"], "auditoria": resultado}


def grafico_svg():
    resultado = demo()["auditoria"]
    pares = resultado["pares"]
    W, linha_h, topo = 820, 52, 96
    H = topo + len(pares) * linha_h + 60
    x0, largura, maximo = 230, 470, 12.0
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">',
        '<defs><linearGradient id="fundo" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#04182e"/><stop offset="1" stop-color="#072a4a"/>'
        '</linearGradient><linearGradient id="barra" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#0284c7"/><stop offset="1" stop-color="#38bdf8"/>'
        '</linearGradient></defs>',
        f'<rect width="{W}" height="{H}" fill="url(#fundo)"/>',
        '<text x="36" y="44" font-family="sans-serif" font-size="24" '
        'font-weight="bold" fill="#e0f2fe">ARA 118 · Acessibilidade do Zero</text>',
        f'<text x="36" y="70" font-family="sans-serif" font-size="14" '
        f'fill="#7dd3fc">Contraste dos pares da demo — nota '
        f'{resultado["nota"]}/100 · linha = meta AA 4.5:1</text>',
    ]
    x_meta = x0 + largura * META_AA_NORMAL / maximo
    for i, p in enumerate(pares):
        y = topo + i * linha_h
        w = min(largura, largura * p["contraste"] / maximo)
        cor = "url(#barra)" if p["aprovado"] else "#f87171"
        partes.append(
            f'<text x="36" y="{y + 20}" font-family="sans-serif" font-size="14" '
            f'fill="#e0f2fe">{p["nome"]}</text>')
        partes.append(
            f'<rect x="{x0}" y="{y + 4}" width="{largura}" height="18" rx="9" '
            f'fill="#ffffff" fill-opacity="0.10"/>')
        partes.append(
            f'<rect x="{x0}" y="{y + 4}" width="{w:.0f}" height="18" rx="9" '
            f'fill="{cor}"/>')
        partes.append(
            f'<text x="{x0 + largura + 14}" y="{y + 20}" font-family="sans-serif" '
            f'font-size="14" font-weight="bold" fill="#bae6fd">'
            f'{p["contraste"]}:1 {p["nivel"]}</text>')
    partes.append(
        f'<line x1="{x_meta:.0f}" y1="{topo - 8}" x2="{x_meta:.0f}" '
        f'y2="{topo + len(pares) * linha_h - 18}" stroke="#facc15" '
        f'stroke-width="2" stroke-dasharray="6 5"/>')
    partes.append(
        f'<text x="36" y="{H - 18}" font-family="sans-serif" font-size="12" '
        f'fill="#7dd3fc">Contraste WCAG calculado localmente · demo de '
        f'{DATA_REFERENCIA} · nada sai desta máquina</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"

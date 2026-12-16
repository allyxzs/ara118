# ARA 118 · Acessibilidade do Zero

![Demonstração do ARA 118](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 118: pessoa de braços abertos em azul-céu">

**Fundamentos para criar produtos que incluem todos** — com contas de
verdade, não só boas intenções. Teste o contraste das suas cores e o
tamanho dos seus botões ao vivo, e audite uma página inteira com nota e
correções sugeridas. Tudo local, sem conta e sem nuvem.

## O que ele faz

- **Contraste WCAG de verdade**: razão de luminância entre texto e
  fundo, com níveis AA/AAA para texto normal e grande.
- **Correção automática**: se um par reprova, ele sugere a cor mais
  próxima da original que atinge a meta (escurecendo ou clareando).
- **Alvos de toque**: abaixo de 44px o dedo erra; 48px é o confortável.
- **Auditoria com nota 0–100**: pares de cor + alvos + fonte base, com a
  lista do que corrigir primeiro.
- **Laboratórios ao vivo** na página: seletores de cor, slider de fonte
  e slider de tamanho de botão com veredito instantâneo.

## Demonstração (saída real)

```console
$ ./bin/ara118 demo
ARA 118 · Acessibilidade do Zero — demo offline (2026-12-16)
Site: Loja Exemplo (fictícia)
Nota 44/100: 4 de 9 itens aprovados, 5 problema(s) para corrigir.

Pares de cor:
  Texto principal        #1F2937 sobre #FFFFFF · 14.68:1 · AAA
  Texto secundário       #9CA3AF sobre #FFFFFF · 2.54:1 · reprovado
  Botão comprar          #FFFFFF sobre #2563EB · 5.17:1 · AA
  Preço em destaque      #F59E0B sobre #FFFFFF · 2.15:1 · reprovado
  Rodapé                 #6B7280 sobre #111827 · 3.67:1 · reprovado

Para corrigir:
  - Contraste 2.54:1 em “Texto secundário” (meta AA 4.5:1). Sugestão: texto #727780 (4.5:1).
  - Alvo “Ícone de busca” tem 32px no menor lado; o mínimo confortável é 44px.
  - Fonte base de 15px é pequena para leitura; use pelo menos 16px.
```

## A interface

Painel escuro azul com vidro fosco e neon azul-céu, cartões grandes de
alto contraste — a própria página pratica o que ensina.

![Print da interface do ARA 118](assets/print.png)

![Gráfico de contraste dos pares da demo](assets/grafico.svg)

## Como rodar

Requer Python 3.10 ou mais novo. Só biblioteca padrão — nada para instalar.

```bash
./bin/ara118 demo                          # auditoria offline da loja fictícia
./bin/ara118 auditar exemplo/auditoria.json
./bin/ara118 contraste '#9CA3AF' '#FFFFFF' # um par de cores, com sugestão
./bin/ara118 serve                         # laboratório em http://127.0.0.1:1180/
make check                                 # testes + gráfico byte a byte
```

## API local (127.0.0.1:1180)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara118","porta":1180}` |
| `GET /api/demo` | a auditoria da demo em JSON |
| `POST /api/contraste` | `{"texto":"#9CA3AF","fundo":"#FFFFFF"}` → razão, nível e correção |
| `POST /api/auditar` | pares + alvos + fonte → nota e problemas |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

## Privacidade

Servidor só em `127.0.0.1:1180`, nenhuma chamada de rede externa, nada
gravado em disco. Suas cores e auditorias não saem desta máquina.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).

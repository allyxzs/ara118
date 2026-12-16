"""Página do ARA 118: escuro azul, vidro, neon azul-céu, cartões
grandes de alto contraste. Interação: testar contraste de cores e
tamanhos de toque ao vivo."""

from . import core


def pagina_html():
    demo = core.demo()
    aud = demo["auditoria"]
    cartoes = []
    for p in aud["pares"]:
        selo = "aprovado" if p["aprovado"] else "reprovado"
        classe = "ok" if p["aprovado"] else "ruim"
        cartoes.append(
            f'<article class="cartao"><div class="amostra" '
            f'style="background:{p["fundo"]};color:{p["texto"]}">Aa</div>'
            f'<h3>{p["nome"]}</h3><p class="razao">{p["contraste"]}:1</p>'
            f'<span class="selo {classe}">{p["nivel"]} · {selo}</span></article>')
    problemas = "".join(f"<li>{p}</li>" for p in aud["problemas"])
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 118 · Acessibilidade do Zero</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,sans-serif;
color:#e0f2fe;background:radial-gradient(900px 520px at 90% -10%,#0369a1 0,transparent 60%),
radial-gradient(700px 500px at -10% 110%,#1e3a8a 0,transparent 55%),
linear-gradient(160deg,#020f1e,#062544 60%,#04182e);min-height:100vh}}
main{{max-width:1120px;margin:0 auto;padding:28px 20px 48px}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}}
nav span{{padding:8px 18px;border-radius:999px;border:1px solid #38bdf855;
background:#ffffff10;font-size:14px}}nav .ativo{{background:#0284c7;color:#fff;
box-shadow:0 0 18px #38bdf888}}
h1{{font-size:42px;margin:0 0 6px}}h1 em{{color:#38bdf8;font-style:normal;
text-shadow:0 0 22px #38bdf866}}
.sub{{color:#bae6fd;max-width:660px;line-height:1.6;font-size:17px}}
.vidro{{background:#ffffff0d;border:1px solid #ffffff1f;border-radius:26px;
padding:26px;backdrop-filter:blur(14px);box-shadow:0 18px 40px #0006;margin-top:20px}}
.vidro h2{{margin:0 0 6px;font-size:24px}}
.nota{{font-size:64px;font-weight:800;color:#38bdf8;line-height:1;
text-shadow:0 0 28px #38bdf877}}
.grade{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
gap:16px;margin-top:18px}}
.cartao{{background:#ffffff0d;border:1px solid #ffffff22;border-radius:22px;
padding:18px;text-align:center}}
.amostra{{height:84px;border-radius:16px;display:flex;align-items:center;
justify-content:center;font-size:40px;font-weight:800;margin-bottom:12px}}
.cartao h3{{margin:0;font-size:16px}}.razao{{font-size:30px;font-weight:800;margin:6px 0}}
.selo{{padding:4px 14px;border-radius:999px;font-size:13px;font-weight:700}}
.ok{{background:#0ea5e933;color:#7dd3fc;border:1px solid #38bdf8}}
.ruim{{background:#ef44442b;color:#fca5a5;border:1px solid #f87171}}
.lab{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}
@media(max-width:820px){{.lab{{grid-template-columns:1fr}}}}
label{{display:block;margin:14px 0 6px;color:#bae6fd;font-weight:600}}
input[type=color]{{width:100%;height:56px;border:1px solid #ffffff33;
border-radius:14px;background:#ffffff10;padding:4px;cursor:pointer}}
input[type=range]{{width:100%;accent-color:#38bdf8;height:32px}}
#previa{{border-radius:18px;padding:26px;text-align:center;transition:.2s}}
#previa .grande{{font-size:34px;font-weight:800;margin:0}}
#veredito{{font-size:20px;font-weight:800;margin-top:14px}}
#alvo-demo{{margin:16px auto;background:linear-gradient(90deg,#0284c7,#38bdf8);
border:none;border-radius:14px;color:#fff;font-weight:700;cursor:pointer;
box-shadow:0 0 18px #38bdf866}}
ul{{line-height:1.65;color:#e0f2fe;font-size:16px}}
footer{{color:#7dd3fc;font-size:14px;margin-top:26px;line-height:1.6}}
</style></head><body><main>
<nav><span class="ativo">Contraste</span><span>Alvos de toque</span>
<span>Texto legível</span><span>Auditoria</span></nav>
<h1>Acessibilidade <em>do Zero</em></h1>
<p class="sub">Fundamentos para criar produtos que incluem todos — com contas
de verdade. Teste cores e tamanhos de toque ao vivo; a nota abaixo é da
auditoria de um site fictício.</p>

<section class="vidro"><h2>Laboratório de contraste</h2>
<div class="lab"><div>
<label for="cor-texto">Cor do texto</label>
<input type="color" id="cor-texto" value="#9ca3af">
<label for="cor-fundo">Cor do fundo</label>
<input type="color" id="cor-fundo" value="#ffffff">
<label for="fonte">Tamanho da fonte: <span id="fonte-v">16</span>px</label>
<input type="range" id="fonte" min="10" max="36" value="16">
</div><div>
<div id="previa"><p class="grande">Ler tem que ser fácil</p>
<p id="previa-p">Texto de exemplo para julgar a leitura com os próprios olhos.</p></div>
<p id="veredito"></p>
</div></div></section>

<section class="vidro"><h2>Laboratório de alvo de toque</h2>
<label for="alvo">Tamanho do botão: <span id="alvo-v">32</span>px</label>
<input type="range" id="alvo" min="20" max="72" value="32">
<div style="text-align:center"><button id="alvo-demo">Toque aqui</button>
<p id="alvo-veredito" style="font-weight:700"></p></div>
<p style="color:#bae6fd;line-height:1.6">Dedos não são cursores: abaixo de
44px o toque erra muito; 48px é o tamanho confortável recomendado.</p></section>

<section class="vidro"><div style="display:flex;gap:24px;align-items:center;flex-wrap:wrap">
<div class="nota">{aud["nota"]}<small style="font-size:22px;color:#bae6fd">/100</small></div>
<div><h2 style="margin:0">Auditoria da demo — {demo["site"]}</h2>
<p style="color:#bae6fd">{aud["resumo"]}</p></div></div>
<div class="grade">{''.join(cartoes)}</div>
<h3 style="margin:22px 0 4px">Para corrigir</h3><ul>{problemas}</ul></section>

<footer>Contraste pela fórmula WCAG 2.x, calculado no seu navegador e
conferido pela API local. Roda só em 127.0.0.1:1180, sem rede externa.</footer>
</main><script>
function lum(hex){{const c=[1,3,5].map(i=>parseInt(hex.substr(i,2),16)/255)
 .map(v=>v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4));
 return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2];}}
function atualizar(){{
 const t=document.getElementById('cor-texto').value;
 const f=document.getElementById('cor-fundo').value;
 const fonte=+document.getElementById('fonte').value;
 document.getElementById('fonte-v').textContent=fonte;
 const l1=lum(t),l2=lum(f);
 const razao=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
 const grande=fonte>=24, meta=grande?3:4.5;
 const nivel=razao>=(grande?4.5:7)?'AAA':razao>=meta?'AA':'reprovado';
 const previa=document.getElementById('previa');
 previa.style.background=f;previa.style.color=t;
 document.getElementById('previa-p').style.fontSize=fonte+'px';
 const v=document.getElementById('veredito');
 v.textContent=razao.toFixed(2)+':1 · '+nivel+(nivel==='reprovado'
   ?' — abaixo da meta AA de '+meta+':1':' — passa na meta AA de '+meta+':1');
 v.style.color=nivel==='reprovado'?'#fca5a5':'#7dd3fc';
}}
function alvo(){{
 const n=+document.getElementById('alvo').value;
 document.getElementById('alvo-v').textContent=n;
 const b=document.getElementById('alvo-demo');
 b.style.width=Math.max(n,110)+'px';b.style.height=n+'px';
 const v=document.getElementById('alvo-veredito');
 v.textContent=n>=48?'Ideal: toque confortável para todo mundo.'
  :n>=44?'Mínimo aceitável (44px).':'Pequeno demais: dedos vão errar.';
 v.style.color=n>=44?'#7dd3fc':'#fca5a5';
}}
['cor-texto','cor-fundo','fonte'].forEach(id=>
 document.getElementById(id).addEventListener('input',atualizar));
document.getElementById('alvo').addEventListener('input',alvo);
atualizar();alvo();
</script></body></html>"""

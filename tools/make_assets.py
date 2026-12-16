#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 118 (PIL, determinístico).

Cena: painel escuro azul com cartões grandes de contraste; no GIF a
cor do texto escurece quadro a quadro e a razão sobe até passar no AA.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
W, H = 820, 460
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def f(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def cena(cinza, razao, nivel):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(2 + 4 * t), int(15 + 25 * t), int(30 + 44 * t)))
    d.ellipse([560, -220, 1000, 200], fill=(3, 80, 130))
    for i, rotulo in enumerate(["Contraste", "Alvos de toque", "Auditoria"]):
        x = 36 + i * 168
        cor = (2, 132, 199) if i == 0 else (255, 255, 255, 28)
        d.rounded_rectangle([x, 26, x + 156, 58], radius=16, fill=cor)
        d.text((x + 78, 42), rotulo, font=f(R, 14), fill=(224, 242, 254), anchor="mm")
    d.text((36, 76), "Acessibilidade do Zero", font=f(B, 32), fill=(224, 242, 254))
    d.text((36, 118), "ARA 118 · contraste WCAG e alvos de toque ao vivo",
           font=f(R, 15), fill=(186, 230, 253))
    # Cartão-herói: prévia branca com o texto mudando de cor.
    d.rounded_rectangle([36, 152, 500, 424], radius=24, fill=(255, 255, 255))
    d.text((268, 232), "Ler tem que", font=f(B, 44), fill=(cinza, cinza, cinza + 6), anchor="mm")
    d.text((268, 284), "ser fácil", font=f(B, 44), fill=(cinza, cinza, cinza + 6), anchor="mm")
    d.text((268, 338), "Texto de exemplo para julgar a leitura.",
           font=f(R, 16), fill=(cinza, cinza, cinza + 6), anchor="mm")
    ok = nivel != "reprovado"
    d.rounded_rectangle([168, 368, 368, 404], radius=18,
                        fill=(2, 132, 199) if ok else (220, 38, 38))
    d.text((268, 386), f"{razao}:1 · {nivel}", font=f(B, 17),
           fill=(255, 255, 255), anchor="mm")
    # Cartões laterais: nota e alvo de toque.
    d.rounded_rectangle([524, 152, 784, 282], radius=24, fill=(10, 45, 80),
                        outline=(255, 255, 255), width=1)
    d.text((654, 196), "44", font=f(B, 52), fill=(56, 189, 248), anchor="mm")
    d.text((654, 240), "nota da auditoria /100", font=f(R, 14),
           fill=(186, 230, 253), anchor="mm")
    d.rounded_rectangle([524, 298, 784, 424], radius=24, fill=(10, 45, 80),
                        outline=(255, 255, 255), width=1)
    d.rounded_rectangle([584, 330, 724, 378], radius=14, fill=(2, 132, 199))
    d.text((654, 354), "Toque aqui · 48px", font=f(B, 15), fill=(255, 255, 255), anchor="mm")
    d.text((654, 402), "alvo confortável para dedos", font=f(R, 13),
           fill=(186, 230, 253), anchor="mm")
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena(55, "11.82", "AAA").save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(g, r, n) for g, r, n in [
        (156, "2.73", "reprovado"), (156, "2.73", "reprovado"),
        (128, "3.93", "reprovado"), (107, "5.29", "AA"),
        (85, "7.40", "AAA"), (55, "11.82", "AAA"), (55, "11.82", "AAA")]]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=430, loop=0)
    print("assets do ara118 gerados")


if __name__ == "__main__":
    main()

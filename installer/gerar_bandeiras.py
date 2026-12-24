"""Desenha as três bandeiras do seletor de idioma em três tamanhos. Uso, com Pillow: python gerar_bandeiras.py"""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

W, H, Z = 360, 240, 4                                        # desenho ampliado; depois é reduzido para cada tamanho


def canvas(color):
    image = Image.new('RGB', (W * Z, H * Z), color)
    pen = ImageDraw.Draw(image)
    return image, lambda kind, points, fill: getattr(pen, kind)([(x * Z, y * Z) for x, y in points], fill=fill)


def en():
    """Estados Unidos: 13 listras e, no canto, 50 estrelas em 9 fileiras de 6 e 5."""
    white = '#FFFFFF'
    image, draw = canvas(white)
    for i in range(0, 13, 2):
        draw('rectangle', [(0, H * i / 13), (W, H * (i + 1) / 13)], '#B22234')
    cw, ch = W * 2 / 5, H * 7 / 13
    draw('rectangle', [(0, 0), (cw, ch)], '#3C3B6E')
    for row in range(9):
        for col in range(6 - row % 2):
            x, y = cw * (1 + 2 * col + row % 2) / 12, ch * (row + 1) / 10
            points = [(x + r * sin(k * pi / 5), y - r * cos(k * pi / 5)) for k in range(10) for r in [7.4 if k % 2 == 0 else 2.9]]
            draw('polygon', points, white)
    return image


def ja():
    image, draw = canvas('#FFFFFF')
    draw('ellipse', [(W / 2 - 72, H / 2 - 72), (W / 2 + 72, H / 2 + 72)], '#BC002D')
    return image


def pt():
    image, draw = canvas('#009739')
    draw('polygon', [(29, H / 2), (W / 2, 29), (W - 29, H / 2), (W / 2, H - 29)], '#FEDD00')
    globe, r = Image.new('RGB', image.size, '#012169'), 60
    pen = ImageDraw.Draw(globe)
    x, y = W / 2 - 35, H / 2 + 145                             # faixa branca: arco com o centro abaixo do globo
    for radius, fill in ((164, '#FFFFFF'), (146, '#012169')):
        pen.ellipse([(x - radius) * Z, (y - radius) * Z, (x + radius) * Z, (y + radius) * Z], fill=fill)
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).ellipse([(W / 2 - r) * Z, (H / 2 - r) * Z, (W / 2 + r) * Z, (H / 2 + r) * Z], fill=255)
    image.paste(globe, (0, 0), mask)
    return image


def main():
    folder = Path(__file__).resolve().parent / 'upgraded_installer/assets'
    for flag in (en, ja, pt):
        art = flag()
        for width in (36, 54, 72):
            small = art.resize((width, width * 2 // 3), Image.LANCZOS)
            ImageDraw.Draw(small).rectangle([0, 0, width - 1, width * 2 // 3 - 1], outline='#8FA1B3')
            small.save(folder / f'flag_{flag.__name__}_{width}.png', optimize=True)


if __name__ == '__main__':
    main()

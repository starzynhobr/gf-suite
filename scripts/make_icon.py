"""Gera backend/gf_suite/assets/app-icon.ico (e .png): o selo "GF" roxo da barra da suíte."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "backend" / "gf_suite" / "assets"
SIZE = 256


def main() -> None:
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), radius=56, fill=(139, 92, 246, 255))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 124)
    except OSError:
        font = ImageFont.load_default(124)
    box = draw.textbbox((0, 0), "GF", font=font)
    x = (SIZE - (box[2] - box[0])) / 2 - box[0]
    y = (SIZE - (box[3] - box[1])) / 2 - box[1]
    draw.text((x, y), "GF", font=font, fill=(255, 255, 255, 255))
    image.save(OUT / "app-icon.png")
    image.save(OUT / "app-icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(OUT / "app-icon.ico")


if __name__ == "__main__":
    main()

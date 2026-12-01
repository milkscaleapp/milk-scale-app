from pathlib import Path
from io import BytesIO
import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "android" / "app" / "src" / "main" / "res"

# One master artwork is shared by the HTML loading screen and Android launcher.
SOURCE_ICON = ROOT / "assets" / "milk-scale-icon.svg"

def render(size):
    png = cairosvg.svg2png(
        url=str(SOURCE_ICON),
        output_width=size,
        output_height=size,
    )
    return Image.open(BytesIO(png)).convert("RGBA")

RES.mkdir(parents=True, exist_ok=True)
launcher_432 = render(432)

# Android adaptive icons still require foreground/background entries in XML.
# The foreground is generated from the one master image; background is a
# built-in solid color, not a separately maintained/uploaded image asset.
adaptive = RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/white"/>
    <foreground android:drawable="@drawable/milk_scale_launcher_foreground"/>
</adaptive-icon>
"""
(adaptive / "ic_launcher.xml").write_text(xml, encoding="utf-8")
(adaptive / "ic_launcher_round.xml").write_text(xml, encoding="utf-8")

drawable = RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
launcher_432.save(drawable / "milk_scale_launcher_foreground.png")

# Legacy launcher icons are also rendered directly from the same master image.
for density, px in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    icon = render(px)
    icon.save(folder / "ic_launcher.png")
    icon.save(folder / "ic_launcher_round.png")

print("Generated Milk Scale launcher icons from assets/milk-scale-icon.svg.")

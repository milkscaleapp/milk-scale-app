from pathlib import Path
from io import BytesIO
import shutil
import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "android" / "app" / "src" / "main" / "res"

# One complete master artwork is shared by the loading screen and launcher.
SOURCE_ICON = ROOT / "assets" / "milk-scale-icon.svg"

def render(size):
    png = cairosvg.svg2png(
        url=str(SOURCE_ICON),
        output_width=size,
        output_height=size,
    )
    return Image.open(BytesIO(png)).convert("RGBA")

RES.mkdir(parents=True, exist_ok=True)

# Android 12+ system splash screen: use a padded, rounded version so
# the system's splash-icon viewport does not make the calculator look zoomed.
splash_folder = RES / "drawable-nodpi"
splash_folder.mkdir(parents=True, exist_ok=True)
master = render(1024)
canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
art_size = 700
art = master.resize((art_size, art_size), Image.Resampling.LANCZOS)
offset = (1024 - art_size) // 2
canvas.alpha_composite(art, (offset, offset))

# Round the outer silhouette of the splash artwork, retaining transparency
# in the corners so it appears soft on the system's light splash background.
from PIL import ImageDraw
mask = Image.new("L", (1024, 1024), 0)
draw = ImageDraw.Draw(mask)
draw.rounded_rectangle((offset, offset, offset + art_size - 1, offset + art_size - 1),
                       radius=150, fill=255)
canvas.putalpha(Image.composite(canvas.getchannel("A"), Image.new("L", (1024, 1024), 0), mask))
canvas.save(splash_folder / "milk_scale_splash.png")

# Use complete, single-image launcher icons rather than Android adaptive
# foreground/background layers. This keeps the full artwork together.
adaptive = RES / "mipmap-anydpi-v26"
if adaptive.exists():
    shutil.rmtree(adaptive)

# Remove the old generated foreground layer if it exists.
old_foreground = RES / "drawable" / "milk_scale_launcher_foreground.png"
if old_foreground.exists():
    old_foreground.unlink()

for density, px in [
    ("mdpi", 48),
    ("hdpi", 72),
    ("xhdpi", 96),
    ("xxhdpi", 144),
    ("xxxhdpi", 192),
]:
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    icon = render(px)
    icon.save(folder / "ic_launcher.png")
    icon.save(folder / "ic_launcher_round.png")

print("Generated complete Milk Scale launcher icons from assets/milk-scale-icon.svg.")

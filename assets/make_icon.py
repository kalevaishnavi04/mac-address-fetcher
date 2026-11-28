"""Generate assets/app.ico (simple network-node icon)."""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=52, fill=(31, 79, 216, 255))
c = (S // 2, S // 2)
for dx, dy in ((-62, -52), (62, -52), (-62, 58), (62, 58)):
    d.line((c[0], c[1], c[0] + dx, c[1] + dy), fill=(255, 255, 255, 255), width=10)
    d.ellipse((c[0] + dx - 20, c[1] + dy - 20, c[0] + dx + 20, c[1] + dy + 20), fill="white")
d.ellipse((c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34), fill=(22, 138, 74, 255), outline="white", width=8)
img.save(
    os.path.join(HERE, "app.ico"),
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
print("icon written")

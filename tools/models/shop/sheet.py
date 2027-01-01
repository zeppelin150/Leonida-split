"""One picture of many models: their hero pictures side by side, with the names under them."""
import math


def sheet(shots, names, out, wide=480, cols=None):
    """Pastes the pictures forge.py has already drawn. A model that has none yet is left as an empty square."""
    from PIL import Image, ImageDraw
    cols = cols or max(1, math.ceil(math.sqrt(len(names))))
    high, foot = round(wide * 2 / 3), 24
    page = Image.new("RGB", (cols * wide, math.ceil(len(names) / cols) * (high + foot)), "#1d1f22")
    pen = ImageDraw.Draw(page)
    for k, name in enumerate(names):
        x, y = k % cols * wide, k // cols * (high + foot)
        path = shots / f"{name}_hero.jpg"
        if path.exists():
            picture = Image.open(path).convert("RGB")
            picture.thumbnail((wide - 4, high - 4), Image.LANCZOS)
            page.paste(picture, (x + (wide - picture.width) // 2, y + 2))
        pen.text((x + 8, y + high + 5), name, fill="#e8e4da")
    page.save(out, quality=90)
    return out

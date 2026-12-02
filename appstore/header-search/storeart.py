"""App Store product page header (3840x1646) and search results (3840x2560)
art. No text: a generated background plus the app's own screenshots set in
phone frames that rise from the bottom edge, kept around the safe area.

Header safe area 1646x661 at (1097, 493); search safe area 2168x1030 at (836, 765).
"""
from PIL import Image, ImageDraw, ImageFilter

HEADER = (3840, 1646)
SEARCH = (3840, 2560)


def cover(img, w, h, fx=0.5, fy=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = int((img.width - w) * fx)
    y = int((img.height - h) * fy)
    return img.crop((x, y, x + w, y + h))


def vignette(canvas, strength=130):
    w, h = canvas.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((-w * 0.25, -h * 0.25, w * 1.25, h * 1.25), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(w, h) // 5))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, strength))
    canvas.alpha_composite(Image.composite(Image.new("RGBA", (w, h), (0, 0, 0, 0)), dark, m))


def glow(canvas, center, radius, color, alpha=120):
    w, h = canvas.size
    m = Image.new("L", (w, h), 0)
    cx, cy = center
    ImageDraw.Draw(m).ellipse((cx - radius, cy - radius * 0.6, cx + radius, cy + radius * 0.6), fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(radius // 2))
    canvas.alpha_composite(Image.composite(Image.new("RGBA", (w, h), color + (255,)), Image.new("RGBA", (w, h), (0, 0, 0, 0)), m))


def rounded_mask(size, r, bottom=True):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    w, h = size
    d.rounded_rectangle((0, 0, w - 1, h - 1 + (0 if bottom else r * 2)), r, fill=255)
    return m


def phone(screen, width, frame=(18, 18, 22), bezel_ratio=0.028, radius_ratio=0.15, bottom=True, ss=2, rim=(90, 90, 100)):
    """Screen image -> RGBA phone (black bezel, rounded). bottom=False leaves
    the lower edge square (for screens cropped at the bottom)."""
    W = width * ss
    short = W * min(1, screen.height / screen.width)  # bezel follows the short side
    b = max(4, int(short * bezel_ratio))
    sw = W - 2 * b
    sh = round(screen.height * sw / screen.width)
    scr = screen.convert("RGB").resize((sw, sh), Image.LANCZOS)
    H = sh + b * (2 if bottom else 1)
    R = int(min(W, H) * radius_ratio)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    body = Image.new("RGBA", (W, H), frame + (255,))
    out.paste(body, (0, 0), rounded_mask((W, H), R, bottom))
    # thin light rim
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle((1, 1, W - 2, H - 2 + (0 if bottom else R * 2)), R, outline=rim + (255,), width=max(2, b // 6))
    out.alpha_composite(edge)
    out.paste(scr, (b, b), rounded_mask((sw, sh), max(4, R - b), bottom))
    return out.resize((width, round(H / ss)), Image.LANCZOS)


def drop(canvas, layer, xy, blur=40, alpha=170, dy=30):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    a = layer.split()[-1].point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (xy[0], xy[1] + dy), a)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    x, y = xy
    l, t = max(0, -x), max(0, -y)
    r = min(layer.width, canvas.width - x)
    b = min(layer.height, canvas.height - y)
    canvas.alpha_composite(layer.crop((l, t, r, b)), (x + l, y + t))


def fade_bottom(canvas, start, color=(0, 0, 0), alpha=200):
    """Darken towards the bottom edge so cut-off phones sink into shadow."""
    w, h = canvas.size
    g = Image.new("L", (1, h), 0)
    for y in range(h):
        if y > start:
            g.putpixel((0, y), int(alpha * ((y - start) / (h - start)) ** 1.6))
    g = g.resize((w, h))
    canvas.alpha_composite(Image.composite(Image.new("RGBA", (w, h), color + (255,)), Image.new("RGBA", (w, h), (0, 0, 0, 0)), g))


def rising_phones(canvas, screens, widths, tops, centers, shadow=(60, 190, 30), sink=None):
    """Place phones (left-to-right list) bottom-anchored; draw sides first,
    middle last. screens are (image, bottom_is_cut) tuples."""
    order = sorted(range(len(screens)), key=lambda i: -abs(i - (len(screens) - 1) / 2))
    for i in order:
        img, cut = screens[i]
        p = phone(img, widths[i], bottom=not cut)
        x = centers[i] - p.width // 2
        drop(canvas, p, (x, tops[i]), blur=shadow[0], alpha=shadow[1], dy=shadow[2])


def save_png(canvas, path):
    canvas.convert("RGB").save(path, optimize=True)


def tilt(layer, angle):
    return layer.rotate(angle, expand=True, resample=Image.BICUBIC)


def place_center(canvas, layer, cx, cy, shadow=(50, 190, 28)):
    drop(canvas, layer, (cx - layer.width // 2, cy - layer.height // 2), blur=shadow[0], alpha=shadow[1], dy=shadow[2])


def icon_tile(icon, size, ss=2):
    """App icon with the iOS rounded-square mask."""
    S = size * ss
    im = icon.convert("RGBA").resize((S, S), Image.LANCZOS)
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), int(S * 0.225), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out.resize((size, size), Image.LANCZOS)


def watch(screen, width, ss=2, case=(38, 38, 44), band=(28, 28, 34)):
    """Apple Watch-like device: rounded case, black screen, band stubs."""
    W = width * ss
    b = int(W * 0.07)
    sw = W - 2 * b
    sh = round(screen.height * sw / screen.width)
    ch = sh + 2 * b
    bw, bh = int(W * 0.72), int(ch * 0.32)
    H = ch + 2 * bh
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    bx = (W - bw) // 2
    d.rounded_rectangle((bx, 0, bx + bw, bh + 60), int(bw * 0.12), fill=band + (255,))
    d.rounded_rectangle((bx, H - bh - 60, bx + bw, H - 1), int(bw * 0.12), fill=band + (255,))
    d.rounded_rectangle((0, bh, W - 1, bh + ch), int(W * 0.24), fill=case + (255,), outline=(110, 110, 120, 255), width=max(2, b // 8))
    # digital crown
    d.rounded_rectangle((W - b // 3, bh + int(ch * 0.22), W - 1, bh + int(ch * 0.36)), b // 6, fill=(80, 80, 90, 255))
    scr = screen.convert("RGB").resize((sw, sh), Image.LANCZOS)
    out.paste(scr, (b, bh + b), rounded_mask((sw, sh), int(sw * 0.18)))
    return out.resize((width, round(H / ss)), Image.LANCZOS)

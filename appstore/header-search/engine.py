"""Shared renderer: CONFIG (in compose_store_art.py) -> out/header-*.png, out/search-*.png."""
from pathlib import Path

from PIL import Image

import storeart as sa


def render(cfg, here):
    here = Path(here)
    raw, out = here / "raw", here / "out"
    out.mkdir(exist_ok=True)
    variants = sorted(p.name for p in (raw / "shots").iterdir() if p.is_dir()) if (raw / "shots").exists() else ["all"]
    for v in variants:
        for kind in ("header", "search"):
            W, H = sa.HEADER if kind == "header" else sa.SEARCH
            bg = Image.open(raw / f"bg-{'wide' if kind == 'header' else 'search'}.png").convert("RGB")
            c = sa.cover(bg, W, H, cfg.get("fx", 0.5), cfg.get("fy", 0.5)).convert("RGBA")
            sa.vignette(c, cfg.get("vignette", 90))
            if cfg.get("glow"):
                cy = 860 if kind == "header" else 1320
                sa.glow(c, (1920, cy), 900 if kind == "header" else 1200, tuple(cfg["glow"]), cfg.get("glow_alpha", 80))
            LAYOUTS[cfg["layout"]](c, cfg, raw, v, kind)
            if cfg.get("fade"):
                sa.fade_bottom(c, 1300 if kind == "header" else 2050, tuple(cfg["fade"]), cfg.get("fade_alpha", 160))
            sa.save_png(c, out / f"{kind}-{v}.png")
    return variants


def _shot(cfg, raw, v, n):
    im = Image.open(raw / "shots" / v / f"{n}.png").convert("RGB")
    if cfg.get("crop"):
        im = im.crop(tuple(cfg["crop"]))
    return im


def _phone(cfg, im, width):
    f = cfg.get("frame", {})
    return sa.phone(im, width, bottom=not cfg.get("cut", False), frame=tuple(f.get("color", (18, 18, 22))),
                    bezel_ratio=f.get("bezel", 0.028), radius_ratio=f.get("radius", 0.15), rim=tuple(f.get("rim", (90, 90, 100))))


def portrait3(c, cfg, raw, v, kind):
    picks = cfg["picks"][kind]
    if kind == "header":
        widths, tops, centers = [560, 640, 560], [560, 420, 560], [1420, 1920, 2420]
    else:
        widths, tops, centers = [760, 860, 760], [880, 700, 880], [1240, 1920, 2600]
    s = cfg.get("scale", 1.0)
    widths = [int(w * s) for w in widths]
    order = [0, 2, 1]
    for i in order:
        p = _phone(cfg, _shot(cfg, raw, v, picks[i]), widths[i])
        sa.drop(c, p, (centers[i] - p.width // 2, tops[i]), blur=60, alpha=190, dy=30)


def landscape(c, cfg, raw, v, kind):
    picks = cfg["picks"][kind]
    if kind == "header":
        side_w, mid_w, cy, dx = 1000, 1640, 823, 1080
    else:
        side_w, mid_w, cy, dx = 1250, 2080, 1280, 1180
    for i, sign, ang in ((0, -1, 6), (2, 1, -6)):
        p = sa.tilt(_phone(cfg, _shot(cfg, raw, v, picks[i]), side_w), ang)
        sa.place_center(c, p, 1920 + sign * dx, cy + 40)
    p = _phone(cfg, _shot(cfg, raw, v, picks[1]), mid_w)
    sa.place_center(c, p, 1920, cy, shadow=(70, 210, 36))


def watch3(c, cfg, raw, v, kind):
    picks = cfg["picks"][kind]
    if kind == "header":
        ws, cy, dx = (500, 640, 500), 823, 660
    else:
        ws, cy, dx = (560, 720, 560), 1280, 760
    for i, sign, ang in ((0, -1, 8), (2, 1, -8)):
        w = sa.tilt(sa.watch(_shot(cfg, raw, v, picks[i]), ws[i]), ang)
        sa.place_center(c, w, 1920 + sign * dx, cy + 30)
    w = sa.watch(_shot(cfg, raw, v, picks[1]), ws[1])
    sa.place_center(c, w, 1920, cy, shadow=(60, 220, 30))


def icon(c, cfg, raw, v, kind):
    size = 620 if kind == "header" else 860
    t = sa.icon_tile(Image.open(raw / "icon.png"), size)
    sa.place_center(c, t, 1920, 823 if kind == "header" else 1280, shadow=(70, 200, 34))


LAYOUTS = {"portrait3": portrait3, "landscape": landscape, "watch3": watch3, "icon": icon}

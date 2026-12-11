import webbrowser
from pathlib import Path
from PIL import Image

SRC_DIR = Path(r"C:\Users\kousi\OneDrive\Desktop\6")
BG_FILE = SRC_DIR / "Gemini_Generated_Image_qg0s3fqg0s3fqg0s.png"
MID_FILE = SRC_DIR / "Gemini_Generated_Image_qg0s3fqg0s3fqg0s (1).png"
FG_FILE = SRC_DIR / "Gemini_Generated_Image_qg0s3fqg0s3fqg0s (2).png"

OUT_DIR = Path.cwd() / "_hero_prep"


def has_existing_alpha(img: Image.Image) -> bool:
    if "A" not in img.getbands():
        return False
    mn, _ = img.getchannel("A").getextrema()
    return mn < 250


def patch_sparkle_rgb(img: Image.Image, dx_frac: float, dy_frac: float) -> Image.Image:
    im = img.convert("RGB").copy()
    w, h = im.size
    x1, y1 = int(w * 0.938), int(h * 0.888)
    x2, y2 = int(w * 0.972), int(h * 0.952)
    bw, bh = x2 - x1, y2 - y1

    sx1 = max(0, min(w - bw, x1 + int(w * dx_frac)))
    sy1 = max(0, min(h - bh, y1 + int(h * dy_frac)))
    src = im.crop((sx1, sy1, sx1 + bw, sy1 + bh))

    mask = Image.new("L", (bw, bh), 255)
    pm = mask.load()
    feather = max(6, int(min(bw, bh) * 0.22))
    for y in range(bh):
        for x in range(bw):
            d = min(x, y, bw - 1 - x, bh - 1 - y)
            if d < feather:
                pm[x, y] = int(255 * (d / feather))

    im.paste(src, (x1, y1), mask)
    return im


def knockout_white(img: Image.Image, remove_enclosed_pockets: bool = True) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    bg_mask = bytearray(w * h)
    stack = []

    def is_outer_white(r: int, g: int, b: int) -> bool:
        return r >= 240 and g >= 240 and b >= 240 and (max(r, g, b) - min(r, g, b)) <= 12

    def is_strict_white(r: int, g: int, b: int) -> bool:
        return r >= 248 and g >= 248 and b >= 248 and (max(r, g, b) - min(r, g, b)) <= 6

    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not bg_mask[idx] and is_outer_white(*px[x, y][:3]):
                bg_mask[idx] = 1
                stack.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not bg_mask[idx] and is_outer_white(*px[x, y][:3]):
                bg_mask[idx] = 1
                stack.append((x, y))

    while stack:
        x, y = stack.pop()
        if x > 0:
            n = y * w + (x - 1)
            if not bg_mask[n] and is_outer_white(*px[x - 1, y][:3]):
                bg_mask[n] = 1
                stack.append((x - 1, y))
        if x + 1 < w:
            n = y * w + (x + 1)
            if not bg_mask[n] and is_outer_white(*px[x + 1, y][:3]):
                bg_mask[n] = 1
                stack.append((x + 1, y))
        if y > 0:
            n = (y - 1) * w + x
            if not bg_mask[n] and is_outer_white(*px[x, y - 1][:3]):
                bg_mask[n] = 1
                stack.append((x, y - 1))
        if y + 1 < h:
            n = (y + 1) * w + x
            if not bg_mask[n] and is_outer_white(*px[x, y + 1][:3]):
                bg_mask[n] = 1
                stack.append((x, y + 1))

    if remove_enclosed_pockets:
        seen = bytearray(w * h)
        pocket_seeds = []
        for y in range(1, h - 1):
            row = y * w
            for x in range(1, w - 1):
                idx = row + x
                if bg_mask[idx] or seen[idx]:
                    continue
                if is_strict_white(*px[x, y][:3]):
                    comp = []
                    cstack = [(x, y)]
                    seen[idx] = 1
                    while cstack:
                        cx, cy = cstack.pop()
                        comp.append((cx, cy))
                        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                            if 0 <= nx < w and 0 <= ny < h:
                                nidx = ny * w + nx
                                if not bg_mask[nidx] and not seen[nidx] and is_strict_white(*px[nx, ny][:3]):
                                    seen[nidx] = 1
                                    cstack.append((nx, ny))
                    if len(comp) >= 40:
                        for cx, cy in comp:
                            bg_mask[cy * w + cx] = 1
                            pocket_seeds.append((cx, cy))

        while pocket_seeds:
            x, y = pocket_seeds.pop()
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    nidx = ny * w + nx
                    if not bg_mask[nidx] and is_outer_white(*px[nx, ny][:3]):
                        bg_mask[nidx] = 1
                        pocket_seeds.append((nx, ny))

    edge = set()
    for y in range(h):
        row = y * w
        for x in range(w):
            if bg_mask[row + x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                if (
                    (x > 0 and bg_mask[row + x - 1])
                    or (x + 1 < w and bg_mask[row + x + 1])
                    or (y > 0 and bg_mask[row - w + x])
                    or (y + 1 < h and bg_mask[row + w + x])
                ):
                    edge.add((x, y))

    band = set(edge)
    for x, y in edge:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg_mask[ny * w + nx]:
                band.add((nx, ny))

    for x, y in band:
        r, g, b, _ = px[x, y]
        sat = max(r, g, b) - min(r, g, b)
        lum = (r + g + b) // 3
        if sat < 32 and lum > 115:
            af = max(0.0, min(1.0, (248 - lum) / (248 - 108)))
            na = int(round(af * 255))
            if na <= 8:
                px[x, y] = (0, 0, 0, 0)
            else:
                nr = max(0, min(255, int((r - 255 * (1 - af)) / af)))
                ng = max(0, min(255, int((g - 255 * (1 - af)) / af)))
                nb = max(0, min(255, int((b - 255 * (1 - af)) / af)))
                px[x, y] = (nr, ng, nb, na)

    return rgba


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    bg_raw = Image.open(BG_FILE)
    mid_raw = Image.open(MID_FILE)
    fg_raw = Image.open(FG_FILE)

    for label, im in (("BG", bg_raw), ("MID", mid_raw), ("FG", fg_raw)):
        alpha_info = im.getchannel("A").getextrema() if "A" in im.getbands() else "none"
        print(f"{label}: size={im.size}, mode={im.mode}, alpha={alpha_info}, top_left={im.getpixel((10, 10))}")

    print("[1/4] Cleaning BG watermark...")
    bg_clean = patch_sparkle_rgb(bg_raw, dx_frac=-0.036, dy_frac=-0.018)

    print("[2/4] Cutting out MID layer + clearing bottom-right sparkle ghost...")
    if has_existing_alpha(mid_raw):
        mid_clean = mid_raw.convert("RGBA").copy()
    else:
        mid_clean = knockout_white(mid_raw, remove_enclosed_pockets=True)
    mw, mh = mid_clean.size
    mpx = mid_clean.load()
    for y in range(int(mh * 0.84), mh):
        for x in range(int(mw * 0.88), mw):
            mpx[x, y] = (0, 0, 0, 0)

    print("[3/4] Cleaning FG watermark while preserving transparency...")
    if has_existing_alpha(fg_raw):
        orig_a = fg_raw.getchannel("A")
        fg_rgb = patch_sparkle_rgb(fg_raw, dx_frac=0.0, dy_frac=-0.064)
        fg_clean = fg_rgb.convert("RGBA")
        fg_clean.putalpha(orig_a)
    else:
        fg_patched = patch_sparkle_rgb(fg_raw, dx_frac=0.0, dy_frac=-0.064)
        fg_clean = knockout_white(fg_patched, remove_enclosed_pockets=True)

    target_size = bg_clean.size
    if mid_clean.size != target_size:
        mid_clean = mid_clean.resize(target_size, Image.Resampling.LANCZOS)
    if fg_clean.size != target_size:
        fg_clean = fg_clean.resize(target_size, Image.Resampling.LANCZOS)

    print("[4/4] Saving preview layers & composite...")
    bg_clean.save(OUT_DIR / "hero-bg.png")
    mid_clean.save(OUT_DIR / "hero-mid.png")
    fg_clean.save(OUT_DIR / "hero-fg.png")

    comp = Image.alpha_composite(Image.alpha_composite(bg_clean.convert("RGBA"), mid_clean), fg_clean)
    comp.convert("RGB").save(OUT_DIR / "hero-composite-check.png")

    w, h = target_size
    bg_clean.crop((int(w * 0.85), int(h * 0.80), w, h)).save(OUT_DIR / "zoom-bg-corner.png")
    mid_clean.crop((int(w * 0.85), int(h * 0.80), w, h)).save(OUT_DIR / "zoom-mid-corner.png")
    fg_clean.crop((int(w * 0.85), int(h * 0.80), w, h)).save(OUT_DIR / "zoom-fg-corner.png")

    preview = OUT_DIR / "preview.html"
    preview.write_text("""<!doctype html>
<html><body style="margin:0;padding:20px;background:#12151a;color:#edebe4;font-family:monospace">
  <h2>1. Full Composite Check (BG + MID + FG)</h2>
  <img src="hero-composite-check.png?v=2" style="width:100%;max-width:1280px;border:2px solid #fff">
  <h2>2. Watermark Removal Zoom (Bottom-Right Corner)</h2>
  <div style="display:flex;gap:16px;flex-wrap:wrap">
    <div><div>BG Corner</div><img src="zoom-bg-corner.png?v=2" style="width:300px;border:2px solid #fcd34d"></div>
    <div><div>MID Corner (on magenta)</div><img src="zoom-mid-corner.png?v=2" style="width:300px;background:#ff00ff;border:2px solid #fcd34d"></div>
    <div><div>FG Corner (on magenta)</div><img src="zoom-fg-corner.png?v=2" style="width:300px;background:#ff00ff;border:2px solid #fcd34d"></div>
  </div>
  <h2>3. Transparency Cutout Check (on Magenta)</h2>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;max-width:1280px">
    <div><div>Midground</div><img src="hero-mid.png?v=2" style="width:100%;background:#ff00ff;border:2px solid #fff"></div>
    <div><div>Foreground</div><img src="hero-fg.png?v=2" style="width:100%;background:#ff00ff;border:2px solid #fff"></div>
  </div>
</body></html>""", encoding="utf-8")

    print("Done! Opening _hero_prep\\preview.html...")
    webbrowser.open(preview.resolve().as_uri())


if __name__ == "__main__":
    main()

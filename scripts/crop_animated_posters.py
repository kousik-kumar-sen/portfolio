import io
import sys
import webbrowser
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import import_animated_reviews as meta

DEFAULT_PDF = r"C:\Users\kousi\Downloads\INTERTANMENT\ANIMATED MOVIES _261211_124103.pdf"

# Optional per-slug manual overrides if any poster needs a fine-tune later:
# "slug": (trim_top_px, trim_bottom_px, trim_left_px, trim_right_px) on the 1800x2545 scan
MANUAL_TRIM: dict[str, tuple[int, int, int, int]] = {}


def is_white(rgb: tuple[int, int, int], thresh: int = 242) -> bool:
    return rgb[0] >= thresh and rgb[1] >= thresh and rgb[2] >= thresh


def is_dark_banner_px(rgb: tuple[int, int, int]) -> bool:
    # Matches the dark forest-green / charcoal highlight box used behind the numbered labels
    return rgb[0] < 95 and rgb[1] < 115 and rgb[2] < 95


def row_stats(px, w: int, y: int) -> tuple[float, float, bool]:
    white_count = 0
    dark_run = 0
    max_dark_run = 0

    for x in range(w):
        rgb = px[x, y]
        if is_white(rgb):
            white_count += 1
        if x < int(w * 0.85) and is_dark_banner_px(rgb):
            dark_run += 1
            if dark_run > max_dark_run:
                max_dark_run = dark_run
        else:
            dark_run = 0

    right_white = 0
    for x in range(w - 1, -1, -1):
        if is_white(px[x, y]):
            right_white += 1
        else:
            break

    return white_count / w, right_white / w, max_dark_run >= 10


def trim_white_box(img: Image.Image, thresh: int = 242, ratio: float = 0.988, max_frac: float = 0.35) -> tuple[int, int, int, int]:
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    step_x = max(1, w // 250)
    step_y = max(1, h // 250)

    def row_is_white(y: int) -> bool:
        xs = range(0, w, step_x)
        whites = sum(1 for x in xs if is_white(px[x, y], thresh))
        return (whites / len(xs)) >= ratio

    def col_is_white(x: int) -> bool:
        ys = range(0, h, step_y)
        whites = sum(1 for y in ys if is_white(px[x, y], thresh))
        return (whites / len(ys)) >= ratio

    top = 0
    max_y = int(h * max_frac)
    while top < max_y and row_is_white(top):
        top += 1

    bottom = h - 1
    min_y = h - 1 - max_y
    while bottom > min_y and row_is_white(bottom):
        bottom -= 1

    left = 0
    max_x = int(w * max_frac)
    while left < max_x and col_is_white(left):
        left += 1

    right = w - 1
    min_x = w - 1 - max_x
    while right > min_x and col_is_white(right):
        right -= 1

    if left >= right or top >= bottom:
        return 0, 0, w, h
    return left, top, right + 1, bottom + 1


def strip_label_band(stats: list[tuple[float, float, bool]], from_bottom: bool = False) -> int:
    """Returns number of rows to cut from top (or bottom if from_bottom=True)."""
    n = len(stats)
    ordered = list(reversed(stats)) if from_bottom else stats
    scan_limit = max(20, int(n * 0.16))

    # 1) Look for a white gap separating a short top/bottom label band from the poster
    best_cut = 0
    y = 0
    while y < scan_limit:
        wf, rwf, has_dark = ordered[y]
        if wf >= 0.985:
            gap_start = y
            while y < scan_limit and ordered[y][0] >= 0.985:
                y += 1
            gap_end = y
            above = ordered[:gap_start]
            if above and (gap_end - gap_start) >= 2:
                has_banner = any(r[2] for r in above)
                is_narrow = all(r[1] >= 0.08 or r[0] >= 0.985 for r in above)
                if has_banner or is_narrow:
                    best_cut = gap_end
        else:
            y += 1

    if best_cut > 0:
        return best_cut

    # 2) Fallback when the dark green label touches the poster with zero white gap
    head = ordered[: min(8, scan_limit)]
    if any(r[2] for r in head) and any(r[1] >= 0.10 for r in head):
        cut = 0
        while cut < int(n * 0.13):
            wf, rwf, _ = ordered[cut]
            if wf >= 0.985 or rwf >= 0.08:
                cut += 1
            else:
                break
        return cut

    return 0


def crop_clean_poster(raw_img: Image.Image, slug: str) -> tuple[Image.Image, str]:
    full = raw_img.convert("RGB")
    fw, fh = full.size

    # Trim outer A4 white page border first
    b_left, b_top, b_right, b_bot = trim_white_box(full)
    content = full.crop((b_left, b_top, b_right, b_bot))
    cw, ch = content.size

    # Analyze on a fast 450px-wide proxy
    pw = 450
    ph = max(100, int(round(ch * (pw / cw))))
    proxy = content.resize((pw, ph), Image.Resampling.BILINEAR)
    px = proxy.load()

    stats = [row_stats(px, pw, y) for y in range(ph)]
    top_cut_p = strip_label_band(stats, from_bottom=False)
    bot_cut_p = strip_label_band(stats, from_bottom=True)

    scale = ch / ph
    top_cut = int(round(top_cut_p * scale))
    bot_cut = int(round(bot_cut_p * scale))

    # Add 2px buffer on cut edge to avoid a thin 1px label/border fringe
    if top_cut > 0:
        top_cut = min(ch - 50, top_cut + 2)
    if bot_cut > 0:
        bot_cut = min(ch - top_cut - 50, bot_cut + 2)

    if slug in MANUAL_TRIM:
        mt, mb, ml, mr = MANUAL_TRIM[slug]
        cropped = content.crop((ml, mt, cw - mr, ch - mb))
    else:
        cropped = content.crop((0, top_cut, cw, ch - bot_cut))

    # Second trim removes leftover side/top/bottom white margins now that the label is gone
    p_left, p_top, p_right, p_bot = trim_white_box(cropped, thresh=240, ratio=0.985, max_frac=0.25)
    final_img = cropped.crop((p_left, p_top, p_right, p_bot))

    # Shave 2px off all four edges to eliminate white scan anti-aliasing lines
    if final_img.width > 100 and final_img.height > 100:
        final_img = final_img.crop((2, 2, final_img.width - 2, final_img.height - 2))

    return final_img, f"top:-{top_cut:3d}px bot:-{bot_cut:3d}px"


def extract_page_image(doc, page_1_based: int) -> Image.Image:
    page = doc[page_1_based - 1]
    candidates = []
    seen = set()
    for info in page.get_images(full=True):
        xref = info[0]
        if xref in seen:
            continue
        seen.add(xref)
        raw = doc.extract_image(xref).get("image")
        if not raw:
            continue
        im = Image.open(io.BytesIO(raw))
        if im.width >= 180 and im.height >= 180:
            candidates.append((im.height >= im.width * 0.9, im.width * im.height, im))
    if candidates:
        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return candidates[0][2]
    pix = page.get_pixmap(dpi=200)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def main() -> None:
    pdf_path = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PDF)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found at: {pdf_path}")

    covers_dir = Path.cwd() / "public" / "images" / "covers"
    doc = fitz.open(pdf_path)

    for page_num, slug, *_ in meta.MOVIES:
        raw_img = extract_page_image(doc, page_num)
        clean_img, note = crop_clean_poster(raw_img, slug)

        if clean_img.width > meta.MAX_WIDTH:
            new_h = int(round(clean_img.height * (meta.MAX_WIDTH / clean_img.width)))
            clean_img = clean_img.resize((meta.MAX_WIDTH, new_h), Image.Resampling.LANCZOS)

        out_path = covers_dir / f"{slug}.webp"
        clean_img.save(out_path, format="WEBP", quality=meta.WEBP_QUALITY, method=6)
        print(f"  [p.{page_num:02d}] {slug:<38} {note} -> {clean_img.width}x{clean_img.height}")

    doc.close()

    # Rebuild and reopen the visual check grid with cache-busting query strings
    cards = "".join(
        f'<div style="border:2px solid #111;padding:6px;background:#fff">'
        f'<img src="public/images/covers/{s}.webp?v=2" style="width:100%;display:block;border:1px solid #e11d48">'
        f'<div style="font-size:11px;margin-top:4px;word-break:break-all">p.{p:02d} • {s}</div></div>'
        for p, s, *_ in meta.MOVIES
    )
    preview = Path("_poster_check.html")
    preview.write_text(
        f'<body style="margin:0;padding:16px;font-family:monospace;background:#f4f4f5;'
        f'display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px">{cards}</body>',
        encoding="utf-8",
    )
    print("\nDone! Opening refreshed _poster_check.html...")
    webbrowser.open(preview.resolve().as_uri())


if __name__ == "__main__":
    main()
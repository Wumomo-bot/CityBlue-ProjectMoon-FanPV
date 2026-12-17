import math
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

WORK       = Path(r"E:\CityBlue_Work\CityBlue_Meursault")
SRC_NOSUBS = WORK / "CityBlue_Meursault_v6_WhipMatch_NoSubs.mp4"
FONT_DIR   = Path(r"E:\CityBlue_Work\CityBlue_Ishmael_Harpoon_Previz\_fonts")

OUT_SUBS   = WORK / "CityBlue_Meursault_v9_ExactLyrics_Final.mp4"
QC_JPG     = WORK / "CityBlue_Meursault_v9_ExactLyrics_Final_QC.jpg"

FF = get_ffmpeg_exe()
W, H, FPS = 1280, 720, 24.0

PURE_WHITE = (255, 252, 246)
WARM_CREAM = (252, 242, 220)
WARM_GOLD  = (252, 206, 98)
ROSE_CRIM  = (236, 46, 82)

FONT_PATHS = {
    "anton": str(FONT_DIR / "Anton.ttf"),
    "ital":  str(FONT_DIR / "PlayfairDisplay-BlackItalic.ttf"),
}
_FC = {}

def FNT(key, px):
    k = (key, px)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(FONT_PATHS[key], px)
    return _FC[k]

def cl(v, a=0.0, b=1.0):
    return max(a, min(b, v))

def lerp(a, b, u):
    return a + (b - a) * u

def pr(t, t0, d):
    return cl((t - t0) / d)

def e_expo(x):
    x = cl(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))

def load_rgb(path: Path):
    cap = cv2.VideoCapture(str(path))
    assert cap.isOpened(), f"Cannot open {path}"
    out = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        out.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cap.release()
    return out

def measure_ink(text, font, tracking=0.0):
    x = 0.0
    min_y, max_y = 10**9, -10**9
    for i, ch in enumerate(text):
        bb = font.getbbox(ch)
        if bb:
            min_y = min(min_y, bb[1])
            max_y = max(max_y, bb[3])
        x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0.0)
    if min_y > max_y:
        min_y, max_y = 0, font.size
    return x, min_y, max_y

def build_baseline_mask(text, x, baseline_y, font, tracking=0.0, align="left"):
    w, _, _ = measure_ink(text, font, tracking)
    ascent, _ = font.getmetrics()
    cx = x - w * 0.5 if align == "center" else (x - w if align == "right" else x)
    draw_y = baseline_y - ascent
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for ch in text:
        md.text((round(cx), round(draw_y)), ch, font=font, fill=255)
        cx += font.getlength(ch) + tracking
    return np.asarray(mask, dtype=np.uint8), w

def build_subpixel_mask(text, x, y_bot, font, tracking=0.0, aspect_x=1.0, aspect_y=1.0, align="left"):
    w, min_y, max_y = measure_ink(text, font, tracking)
    ink_h = max_y - min_y
    y_top = y_bot - ink_h * aspect_y
    pad = 22
    cw = max(4, int(math.ceil(w)) + pad * 2)
    ch = max(4, int(math.ceil(ink_h)) + pad * 2)
    tmp = Image.new("L", (cw, ch), 0)
    td = ImageDraw.Draw(tmp)
    cx = float(pad)
    draw_y = float(pad) - min_y
    for ch_s in text:
        td.text((cx, draw_y), ch_s, font=font, fill=255)
        cx += font.getlength(ch_s) + tracking
    src = np.asarray(tmp, dtype=np.uint8)
    tx = x - aspect_x * (pad + w * 0.5) if align == "center" else (x - aspect_x * (pad + w) if align == "right" else x - aspect_x * pad)
    ty = y_top - aspect_y * pad
    M = np.array([[aspect_x, 0.0, tx], [0.0, aspect_y, ty]], dtype=np.float32)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def fast_blur_u8(mask_u8, rad):
    if rad < 0.5:
        return mask_u8
    h, w = mask_u8.shape
    small = cv2.resize(mask_u8, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    sig = max(0.5, rad * 0.5)
    k = int(round(sig * 3.0)) * 2 + 1
    blurred = cv2.GaussianBlur(small, (k, k), sig)
    return cv2.resize(blurred, (w, h), interpolation=cv2.INTER_LINEAR)

def composite_solid(dst, mask_u8, col, alpha=1.0, shadow_a=0.90, halo_rad=7.5, halo_a=0.58, glow_col=None, glow_rad=12.0, glow_a=0.0):
    a = cl(alpha)
    if a <= 0.005 or mask_u8.max() < 4:
        return
    if halo_rad > 0.5 and halo_a > 0.01:
        hm = fast_blur_u8(mask_u8, halo_rad)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = 6, 4, 8
        lay[:, :, 3] = np.clip(hm.astype(np.float32) * halo_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    if glow_col is not None and glow_a > 0.01:
        gm = fast_blur_u8(mask_u8, glow_rad)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = glow_col[0], glow_col[1], glow_col[2]
        lay[:, :, 3] = np.clip(gm.astype(np.float32) * glow_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    if shadow_a > 0.01:
        sh = np.roll(np.roll(mask_u8, 3, axis=1), 4, axis=0)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = 5, 3, 7
        lay[:, :, 3] = np.clip(sh.astype(np.float32) * shadow_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    fg = np.zeros((H, W, 4), dtype=np.uint8)
    fg[:, :, 0], fg[:, :, 1], fg[:, :, 2] = col[0], col[1], col[2]
    fg[:, :, 3] = np.clip(mask_u8.astype(np.float32) * a, 0, 255).astype(np.uint8)
    dst.alpha_composite(Image.fromarray(fg, "RGBA"))

def add_chromatic_split(dst, mask_u8, shift=10.0, alpha=0.72, col_l=ROSE_CRIM, col_r=WARM_GOLD):
    a = cl(alpha)
    if a <= 0.01 or mask_u8.max() < 4:
        return
    sh = int(round(shift))
    for ch_m, col in [(np.roll(mask_u8, -sh, axis=1), col_l), (np.roll(mask_u8, +sh, axis=1), col_r)]:
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = col[0], col[1], col[2]
        lay[:, :, 3] = np.clip(ch_m.astype(np.float32) * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))

def render_overlay(fi):
    """
    v9 EXACT OFFICIAL LYRICS — LOWER-LEFT CLEAN LINEAR ANCHOR (LX=68, Y_TOP=546, Y_BOT=656):
      1) F000..F028: "Oh, it's cruel, I know it's" (F000 "Oh, it's cruel," -> F010 "I know it's")
                     / "CRUEL" (F016 warm gold punch!)
      2) F029..F066: "The" / "TRUTH IS" (F038 TRUTH -> F053 IS right beside it)
      3) F067..F107: "I wanna be with" (F067/74/81/89) / "YOU" (F095 sunset gold)
    """
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    LX    = 68.0
    Y_TOP = 546.0
    Y_BOT = 656.0
    f_it  = FNT("ital", 38)
    f_it1 = FNT("ital", 34)

    # PHRASE 1 (F000..F028): "Oh, it's cruel, I know it's" / "CRUEL"
    if fi <= 28:
        fade = 1.0 - pr(fi, 26.5, 2.2)
        if fi >= 0:
            u = e_expo(pr(fi, 0, 3.0))
            m1, _ = build_baseline_mask("Oh, it's cruel,", LX, Y_TOP + lerp(8.0, 0.0, u), f_it1, tracking=0.4, align="left")
            composite_solid(canvas, m1, WARM_CREAM, alpha=0.95 * lerp(0.70, 1.0, u) * fade)
        if fi >= 10:
            u = e_expo(pr(fi, 10, 3.0))
            w_p1 = measure_ink("Oh, it's cruel,  ", f_it1, 0.4)[0]
            m2, _ = build_baseline_mask("I know it's", LX + w_p1, Y_TOP + lerp(8.0, 0.0, u), f_it1, tracking=0.4, align="left")
            composite_solid(canvas, m2, WARM_CREAM, alpha=0.96 * lerp(0.72, 1.0, u) * fade)
        if fi >= 16:
            u = e_expo(pr(fi, 16, 3.0))
            sc = lerp(1.16, 1.00, u)
            mc = build_subpixel_mask("CRUEL", LX, Y_BOT, FNT("anton", 96), tracking=3.5, aspect_x=sc, aspect_y=sc, align="left")
            composite_solid(canvas, mc, WARM_GOLD, alpha=0.99 * lerp(0.84, 1.0, u) * fade, glow_col=WARM_GOLD, glow_rad=14.0, glow_a=0.28)

    # PHRASE 2 (F029..F066): "The" / "TRUTH IS"
    elif fi <= 66:
        fade = 1.0 - pr(fi, 63.5, 3.0)
        if fi >= 29:
            u = e_expo(pr(fi, 29, 2.5))
            m1, _ = build_baseline_mask("The", LX, Y_TOP + lerp(8.0, 0.0, u), f_it, tracking=0.5, align="left")
            composite_solid(canvas, m1, PURE_WHITE if fi < 53 else WARM_CREAM, alpha=0.96 * lerp(0.70, 1.0, u) * fade)
        if fi >= 38:
            f_tr = FNT("anton", 102)
            u = e_expo(pr(fi, 38, 3.5))
            sc = lerp(1.20, 1.00, u)
            mt = build_subpixel_mask("TRUTH", LX, Y_BOT, f_tr, tracking=3.5, aspect_x=sc, aspect_y=sc, align="left")
            if fi <= 41:
                add_chromatic_split(canvas, mt, shift=lerp(12.0, 2.0, pr(fi, 38, 3.5)), alpha=0.78, col_l=ROSE_CRIM, col_r=WARM_GOLD)
            col_tr = PURE_WHITE if fi < 53 else WARM_CREAM
            alp_tr = 0.99 if fi < 53 else 0.84
            composite_solid(canvas, mt, col_tr, alpha=alp_tr * lerp(0.88, 1.0, u) * fade, glow_col=(ROSE_CRIM if fi < 53 else None), glow_rad=14.0, glow_a=0.28)
        if fi >= 53:
            f_tr = FNT("anton", 102)
            w_tr = measure_ink("TRUTH", f_tr, 3.5)[0]
            ui = e_expo(pr(fi, 53, 3.0))
            sci = lerp(1.20, 1.00, ui)
            mi = build_subpixel_mask("IS", LX + w_tr + 22.0, Y_BOT, f_tr, tracking=4.0, aspect_x=sci, aspect_y=sci, align="left")
            if fi <= 55:
                add_chromatic_split(canvas, mi, shift=lerp(10.0, 2.0, pr(fi, 53, 2.5)), alpha=0.72, col_l=WARM_GOLD, col_r=PURE_WHITE)
            composite_solid(canvas, mi, WARM_GOLD, alpha=0.99 * lerp(0.88, 1.0, ui) * fade, glow_col=WARM_GOLD, glow_rad=15.0, glow_a=0.30)

    # PHRASE 3 (F067..F107): "I wanna be with" / "YOU"
    else:
        words = [("I", 67), ("wanna", 74), ("be", 81), ("with", 89)]
        sp_w = f_it.getlength(" ")
        cx = LX
        for w, wf in words:
            ww = measure_ink(w, f_it, 0.4)[0]
            if fi >= wf:
                u = e_expo(pr(fi, wf, 3.0))
                mw, _ = build_baseline_mask(w, cx, Y_TOP + lerp(8.0, 0.0, u), f_it, tracking=0.4, align="left")
                composite_solid(canvas, mw, WARM_CREAM, alpha=0.96 * lerp(0.70, 1.0, u))
            cx += ww + sp_w
        if fi >= 95:
            u = e_expo(pr(fi, 95, 4.0))
            sc = lerp(1.18, 1.00, u)
            my = build_subpixel_mask("YOU", LX, Y_BOT, FNT("anton", 108), tracking=4.5, aspect_x=sc, aspect_y=sc, align="left")
            composite_solid(canvas, my, WARM_GOLD, alpha=0.99 * lerp(0.84, 1.0, u), glow_col=WARM_GOLD, glow_rad=16.0, glow_a=0.32)

    return canvas

def encode_mp4(frames, out_path: Path, audio_src: Path):
    cmd = [
        FF, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", f"{FPS:.6f}", "-i", "-",
        "-i", str(audio_src), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", str(out_path),
    ]
    proc = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.PIPE)
    for fr in frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    assert rc == 0, f"FFmpeg failed ({rc}):\n{err}"

def sha256_audio(path: Path) -> str:
    p = sp.run([FF, "-v", "error", "-i", str(path), "-map", "0:a:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"],
               capture_output=True, text=True, check=True)
    return p.stdout.strip()

def main():
    base_frames = load_rgb(SRC_NOSUBS)
    N = len(base_frames)
    assert N == 108, f"Expected 108f, got {N}"

    sub_frames = []
    for fi in range(N):
        base = Image.fromarray(base_frames[fi], "RGB").convert("RGBA")
        base.alpha_composite(render_overlay(fi))
        sub_frames.append(np.asarray(base.convert("RGB"), dtype=np.uint8))

    encode_mp4(sub_frames, OUT_SUBS, SRC_NOSUBS)
    h1, h2 = sha256_audio(SRC_NOSUBS), sha256_audio(OUT_SUBS)
    assert h1 == h2, f"Audio mismatch! {h1} vs {h2}"
    print(f"SUCCESS -> {OUT_SUBS} ({OUT_SUBS.stat().st_size/1024:.1f} KB, {N}f, {N/FPS:.3f}s)")
    print(f"Audio SHA256 identical: {h2}")

    picks = [
        (3,   "F003 Oh, it's cruel,"),
        (11,  "F011 Oh, it's cruel, I know it's"),
        (18,  "F018 ... / CRUEL!"),
        (38,  "F038 The / TRUTH"),
        (53,  "F053 The / TRUTH IS"),
        (74,  "F074 I wanna"),
        (95,  "F095 I wanna be with / YOU"),
        (107, "F107 Final Sunset Lock"),
    ]
    tw, th, pad = 480, 270, 24
    sheet = Image.new("RGB", (tw * 4, (th + pad) * 2), (14, 12, 16))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.load_default()
    for idx, (qf, label) in enumerate(picks):
        r, c = divmod(idx, 4)
        x0, y0 = c * tw, r * (th + pad)
        sd.text((x0 + 8, y0 + 5), f"F{qf:03d} {qf/FPS:4.2f}s | {label}", fill=(248, 238, 214), font=lf)
        tile = Image.fromarray(sub_frames[qf]).resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(tile, (x0, y0 + pad))
    sheet.save(QC_JPG, quality=92)
    print(f"Saved QC -> {QC_JPG}")

if __name__ == "__main__":
    main()

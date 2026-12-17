import math
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

WORK      = Path(r"E:\CityBlue_Work\CityBlue_Ending_Outis_Faust_Finale")
RAW_VID1  = WORK / "raw_underwater_to_moonbus_0001.mp4"
RAW_VID2  = WORK / "raw_underwater_to_moonbus_0002.mp4"
MASTER_AV = Path(r"D:\360MoveData\Users\whj\Desktop\City blue\City Blue .mp4")
FONT_DIR  = Path(r"E:\CityBlue_Work\CityBlue_Ishmael_Harpoon_Previz\_fonts")

OUT_MP4   = WORK / "CityBlue_DiveToMoon_CityBlue_v16_FinalSynced.mp4"
OUT_QC    = WORK / "CityBlue_DiveToMoon_CityBlue_v16_FinalSynced_QC.jpg"
TEMP_WAV  = WORK / "_audio_2m30s385_to_2m38s012.wav"

FF = get_ffmpeg_exe()
W, H, FPS = 1280, 720, 24.0
T_START = 150.385
N_TOTAL = 183  # 7.625s (2:30.385 -> 2:38.010)

PURE_WHITE = (255, 253, 248)
WARM_CREAM = (242, 236, 218)
ICE_CYAN   = (108, 218, 255)
SKY_BLUE   = (82, 198, 255)
DEEP_NAVY  = (8, 18, 48)
ROSE_RED   = (242, 48, 86)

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
    pad = 28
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

def composite_solid(dst, mask_u8, col, alpha=1.0, shadow_a=0.85, halo_rad=7.0, halo_a=0.52, glow_col=None, glow_rad=14.0, glow_a=0.0):
    a = cl(alpha)
    if a <= 0.005 or mask_u8.max() < 4:
        return
    if halo_rad > 0.5 and halo_a > 0.01:
        hm = fast_blur_u8(mask_u8, halo_rad)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = 5, 10, 24
        lay[:, :, 3] = np.clip(hm.astype(np.float32) * halo_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    if glow_col is not None and glow_a > 0.01:
        gm = fast_blur_u8(mask_u8, glow_rad)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = glow_col[0], glow_col[1], glow_col[2]
        lay[:, :, 3] = np.clip(gm.astype(np.float32) * glow_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    if shadow_a > 0.01:
        sh = np.roll(np.roll(mask_u8, 4, axis=1), 5, axis=0)
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = 4, 8, 22
        lay[:, :, 3] = np.clip(sh.astype(np.float32) * shadow_a * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))
    fg = np.zeros((H, W, 4), dtype=np.uint8)
    fg[:, :, 0], fg[:, :, 1], fg[:, :, 2] = col[0], col[1], col[2]
    fg[:, :, 3] = np.clip(mask_u8.astype(np.float32) * a, 0, 255).astype(np.uint8)
    dst.alpha_composite(Image.fromarray(fg, "RGBA"))

def add_chromatic_split(dst, mask_u8, shift=12.0, alpha=0.72, col_l=ROSE_RED, col_r=ICE_CYAN):
    a = cl(alpha)
    if a <= 0.01 or mask_u8.max() < 4:
        return
    sh = int(round(shift))
    for ch_m, col in [(np.roll(mask_u8, -sh, axis=1), col_l), (np.roll(mask_u8, +sh, axis=1), col_r)]:
        lay = np.zeros((H, W, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = col[0], col[1], col[2]
        lay[:, :, 3] = np.clip(ch_m.astype(np.float32) * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))

def apply_glitch_slices(rgb_u8, intensity=1.0, seed=0):
    """Crisp horizontal kinetic scanline-slice offset (like v3 official PV impact frames!)."""
    if intensity <= 0.01:
        return rgb_u8
    out = rgb_u8.copy()
    rng = np.random.default_rng(seed)
    n_slices = int(round(8 + 10 * intensity))
    for _ in range(n_slices):
        y0 = int(rng.integers(40, H - 60))
        sh = int(rng.integers(6, 28))
        dx = int(rng.integers(-int(38 * intensity), int(38 * intensity) + 1))
        if dx != 0:
            out[y0:y0+sh] = np.roll(out[y0:y0+sh], dx, axis=1)
    # Subtle RGB channel horizontal split on impact
    ch_sh = max(1, int(round(8 * intensity)))
    out[:, :, 0] = np.roll(out[:, :, 0], -ch_sh, axis=1)
    out[:, :, 2] = np.roll(out[:, :, 2], +ch_sh, axis=1)
    return out

def load_upscaled_rgb(path: Path):
    cap = cv2.VideoCapture(str(path))
    assert cap.isOpened(), f"Cannot open {path}"
    out = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        up = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(up, (0, 0), 0.9)
        sharp = np.clip(cv2.addWeighted(up, 1.20, bl, -0.20, 0), 0, 255).astype(np.uint8)
        out.append(sharp)
    cap.release()
    return out

def sample_dis_flow(frames, f_pos: float, dis):
    n = len(frames)
    f_pos = cl(f_pos, 0.0, float(n - 1))
    i0 = int(math.floor(f_pos))
    i1 = min(n - 1, i0 + 1)
    u = f_pos - i0
    if u < 0.02 or i0 == i1:
        return frames[i0]
    if u > 0.98:
        return frames[i1]
    g0 = cv2.cvtColor(frames[i0], cv2.COLOR_RGB2GRAY)
    g1 = cv2.cvtColor(frames[i1], cv2.COLOR_RGB2GRAY)
    fl_f = dis.calc(g0, g1, None)
    fl_b = dis.calc(g1, g0, None)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    w0 = cv2.remap(frames[i0], xx - fl_f[:, :, 0] * u, yy - fl_f[:, :, 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    w1 = cv2.remap(frames[i1], xx - fl_b[:, :, 0] * (1.0 - u), yy - fl_b[:, :, 1] * (1.0 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return cv2.addWeighted(w0, 1.0 - u, w1, u, 0)

def map_out_to_raw(fi: int) -> float:
    """
    0-FRAME BEAT-LOCKED REMAP:
      - F000..F015: slow breathless drift (raw 0 -> 14)
      - F015 (DIVE kick!) -> F043 (DEEP BLUE): energetic plunge (raw 14 -> 48)
      - F043 -> F058 (STAY kick!): rapid rocket ascent -> raw 76 (exact parting-wave breakthrough!)
      - F058 -> F079 (WRONG): emerge from waves into starry sky (raw 76 -> 92)
      - F079 -> F107 (MOON huge kick!): Mephistopheles climbs to iconic moon center (raw 92 -> 117)
      - F107 -> F119: smooth heroic hold/glide (raw 117 -> 120)
    """
    knots = [(0, 0.0), (15, 14.0), (43, 48.0), (52, 68.0), (58, 76.0), (79, 92.0), (101, 120.0)]
    for k in range(len(knots) - 1):
        x0, y0 = knots[k]
        x1, y1 = knots[k + 1]
        if fi <= x1:
            u = (fi - x0) / max(1e-6, (x1 - x0))
            return lerp(y0, y1, u)
    return 120.0

def apply_beat_camera(rgb, fi: int):
    """Crisp, weighty beat-synced camera impulses on DIVE (F015), STAY (F058), and MOON (F107) — ZERO shaky wobble!"""
    sc = 1.0
    ty = 0.0
    if 15 <= fi < 30:
        # Subtle DIVE plunge impulse
        u = pr(fi, 15, 10.0)
        sc = 1.0 + 0.042 * (1.0 - e_expo(u))
    elif 58 <= fi < 72:
        # Crisp STAY upward wave-breakthrough impulse
        u = pr(fi, 58, 9.0)
        sc = 1.0 + 0.055 * (1.0 - e_expo(u))
        ty = -16.0 * (1.0 - e_expo(u))
    px, py = W * 0.5, H * 0.5
    if fi >= 102:
        # Weighty MOON climax push-in lock pivoted on EXACT moon center (474, 308)!
        u = pr(fi, 102, 6.0)
        sc = lerp(1.085, 1.045, e_expo(u))
        px, py = 474.0, 308.0
    if abs(sc - 1.0) < 1e-4 and abs(ty) < 0.2:
        return rgb
    M = np.array([
        [sc, 0.0, (1.0 - sc) * px],
        [0.0, sc, (1.0 - sc) * py + ty],
    ], dtype=np.float32)
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)

def render_dive_and_epic_moon_overlay(fi: int):
    """
    RESTRAINED LEAD-IN (F000..F106) -> EPIC CENTERPIECE MOON (F107..F119)!
    - F000..F106: Quiet, understated lower-left lyrics (30px italic / 54px Anton) so the stunning visuals breathe 100%!
    - F107..F119: MASSIVE CENTERPIECE "MOON" straddling the lower rim of the giant full moon + expanding thin orbital ring!
    """
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(canvas)
    LX, Y_TOP, Y_BOT = 64.0, 558.0, 662.0
    f_it = FNT("ital", 48)
    f_sm = FNT("anton", 96)

    if fi < 30:
        fade = 1.0 - pr(fi, 27.0, 3.0)
        u = e_expo(pr(fi, 0, 3.5))
        m1, _ = build_baseline_mask("Let us", LX, Y_TOP + lerp(6.0, 0.0, u), f_it, tracking=0.5, align="left")
        composite_solid(canvas, m1, WARM_CREAM, alpha=0.88 * lerp(0.7, 1.0, u) * fade, halo_rad=5.0, halo_a=0.45)
        if fi >= 15:
            u2 = e_expo(pr(fi, 15, 3.5))
            sc = lerp(1.14, 1.0, u2)
            md = build_subpixel_mask("DIVE", LX, Y_BOT, f_sm, tracking=3.0, aspect_x=sc, aspect_y=sc, align="left")
            composite_solid(canvas, md, PURE_WHITE, alpha=0.94 * lerp(0.84, 1.0, u2) * fade, glow_col=ICE_CYAN, glow_rad=10.0, glow_a=0.22)

    elif fi < 52:
        fade = 1.0 - pr(fi, 49.0, 3.0)
        words = [("in", 30), ("deep", 34), ("deep", 39)]
        sp_w = f_it.getlength(" ")
        cx = LX
        for w_txt, wf in words:
            ww = measure_ink(w_txt, f_it, 0.4)[0]
            if fi >= wf:
                u = e_expo(pr(fi, wf, 3.0))
                mw, _ = build_baseline_mask(w_txt, cx, Y_TOP + lerp(6.0, 0.0, u), f_it, tracking=0.4, align="left")
                composite_solid(canvas, mw, WARM_CREAM, alpha=0.88 * lerp(0.7, 1.0, u) * fade, halo_rad=5.0, halo_a=0.45)
            cx += ww + sp_w
        if fi >= 43:
            u2 = e_expo(pr(fi, 43, 3.5))
            sc = lerp(1.14, 1.0, u2)
            mb = build_subpixel_mask("BLUE", LX, Y_BOT, f_sm, tracking=3.0, aspect_x=sc, aspect_y=sc, align="left")
            composite_solid(canvas, mb, ICE_CYAN, alpha=0.94 * lerp(0.84, 1.0, u2) * fade, glow_col=ICE_CYAN, glow_rad=12.0, glow_a=0.26)

    elif fi < 102:
        fade = 1.0 - pr(fi, 99.0, 3.0)
        words = [("Stay", 52), ("on", 61), ("the", 67), ("wrong", 75), ("side", 83), ("of", 90), ("the", 96)]
        sp_w = f_it.getlength(" ")
        cx = LX
        for w_txt, wf in words:
            ww = measure_ink(w_txt, f_it, 0.4)[0]
            if fi >= wf:
                u = e_expo(pr(fi, wf, 3.0))
                mw, _ = build_baseline_mask(w_txt, cx, 644.0 + lerp(6.0, 0.0, u), f_it, tracking=0.4, align="left")
                composite_solid(canvas, mw, WARM_CREAM, alpha=0.90 * lerp(0.72, 1.0, u) * fade, halo_rad=5.5, halo_a=0.48)
            cx += ww + sp_w

    else:
        # SHOWSTOPPER: F107..F119 -> EPIC CENTERPIECE "MOON" FRAMING THE GIANT FULL MOON!
        u = e_expo(pr(fi, 102, 3.5))
        fade_out = 1.0

        # Expanding thin geometric moon orbital ring (match-cuts into CITY BLUE circle at F120!)
        mcx, mcy = 474.0, 308.0  # OpenCV-measured exact moon center
        r_ring = lerp(315.0, 304.0, u)
        dr.ellipse([mcx - r_ring, mcy - r_ring, mcx + r_ring, mcy + r_ring], outline=(165, 228, 255, int(145 * fade_out)), width=2)
        # Expanding echo shockwave ring on F107..F114
        for b_ring in (102, 107):
            if b_ring <= fi <= b_ring + 9:
                ue = pr(fi, b_ring, 9.0)
                re = lerp(304.0, 410.0, e_expo(ue))
                dr.ellipse([mcx - re, mcy - re, mcx + re, mcy + re], outline=(112, 218, 255, int(165 * (1.0 - ue) * fade_out)), width=3)

        # Massive architectural "MOON" straddling the lower rim of the giant moon (centered cleanly on the moon!)
        sc = lerp(1.30, 1.00, u)
        mm = build_subpixel_mask("MOON", mcx, 620.0, FNT("anton", 215), tracking=14.0, aspect_x=sc, aspect_y=sc, align="center")
        if (102 <= fi <= 106) or (107 <= fi <= 110):
            sh_m = lerp(18.0, 3.0, pr(fi, 102 if fi <= 106 else 107, 4.0))
            add_chromatic_split(canvas, mm, shift=sh_m, alpha=0.82 * fade_out, col_l=ROSE_RED, col_r=ICE_CYAN)
        # Deep crisp shadow so white/ice-cyan MOON pops dramatically against BOTH the bright moon rim and dark sea!
        composite_solid(canvas, mm, PURE_WHITE, alpha=0.98 * lerp(0.88, 1.0, u) * fade_out, shadow_a=0.92, halo_rad=14.0, halo_a=0.72, glow_col=ICE_CYAN, glow_rad=24.0, glow_a=0.45)

        # Crisp thin horizontal architectural bar + tiny "WRONG SIDE OF THE" micro-caption right above MOON
        bw = 540.0 * u
        dr.line([(mcx - bw * 0.5, 422), (mcx + bw * 0.5, 422)], fill=(185, 236, 255, int(190 * fade_out)), width=2)

    return canvas

def render_cityblue_high_energy(fi_local: int):
    """
    HIGH-ENERGY KINETIC TU TU TI LI LA — CITY BLUE (F120..F182, fi_local=0..62):
    - Electric ultramarine backdrop + counter-rotating geometric HUD rings + corner telemetry
    - Punchy kinetic TU TU TI LI LA + RGB-glitch-slice CITY (fi_local=8) & BLUE (fi_local=23) + beat shockwaves (fi_local=36)!
    """
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
    rad = np.sqrt((xx * 1.1) ** 2 + ((yy - 0.5) * 1.3) ** 2)
    # Subtle beat brightness boost on F128 (8), F143 (23), F156 (36)
    beat_boost = 0.0
    for bf in (0, 5, 32, 39, 53):
        if bf <= fi_local < bf + 6:
            beat_boost = max(beat_boost, 0.14 * (1.0 - (fi_local - bf) / 6.0))
    r = np.clip((10.0 + 16.0 * (1.0 - rad)) * (1.0 + beat_boost), 4, 48)
    g = np.clip((38.0 + 58.0 * (1.0 - rad * 0.85)) * (1.0 + beat_boost), 16, 138)
    b = np.clip((164.0 + 82.0 * (1.0 - rad * 0.65)) * (1.0 + beat_boost), 96, 255)
    canvas = Image.fromarray(np.stack([r, g, b], axis=2).astype(np.uint8), "RGB").convert("RGBA")
    dr = ImageDraw.Draw(canvas)

    # Background giant hollow watermark CITY BLUE
    wm_m = build_subpixel_mask("CITY BLUE", 474.0, 308.0 + 80, FNT("anton", 200), tracking=8.0, align="center")
    wm_edge = cv2.morphologyEx(wm_m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    lay = np.zeros((H, W, 4), dtype=np.uint8)
    lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = 135, 198, 255
    lay[:, :, 3] = np.clip(wm_edge.astype(np.float32) * (0.18 + 0.16 * beat_boost * 5.0), 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(lay, "RGBA"))

    # Counter-rotating geometric rings + shockwave echoes on drum hits!
    cx, cy = 474.0, 308.0
    R1 = 304.0 + 10.0 * beat_boost * 6.0
    dr.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], outline=(135, 208, 255, 95), width=2)
    a1 = (fi_local * 3.8) % 360
    a2 = (-fi_local * 2.6) % 360
    dr.arc([cx - R1 - 14, cy - R1 - 14, cx + R1 + 14, cy + R1 + 14], start=a1, end=a1 + 85, fill=(210, 240, 255, 175), width=3)
    dr.arc([cx - R1 + 14, cy - R1 + 14, cx + R1 - 14, cy + R1 - 14], start=a2, end=a2 + 65, fill=(105, 205, 255, 140), width=2)
    # High-impact F116 (fi_local=0..6) radial burst lines + double shockwave from moon rim!
    if fi_local < 7:
        ub = fi_local / 7.0
        for deg in range(0, 360, 15):
            rad_a = math.radians(deg + fi_local * 2.5)
            r_in = lerp(295.0, 390.0, e_expo(ub))
            r_out = r_in + lerp(110.0, 28.0, ub)
            x1, y1 = cx + math.cos(rad_a) * r_in, cy + math.sin(rad_a) * r_in
            x2, y2 = cx + math.cos(rad_a) * r_out, cy + math.sin(rad_a) * r_out
            dr.line([(x1, y1), (x2, y2)], fill=(195, 240, 255, int(210 * (1.0 - ub))), width=3 if deg % 30 == 0 else 2)
        # Bright cyan rim-pulse on the moon outline itself (no blinding full-screen white!)
        dr.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], outline=(215, 248, 255, int(235 * (1.0 - ub))), width=max(2, int(round(9 * (1.0 - ub)))))

    for bf in (0, 5, 32, 39, 53):
        if bf <= fi_local < bf + 10:
            ue = (fi_local - bf) / 10.0
            re = lerp(304.0, 460.0 if bf == 0 else 430.0, e_expo(ue))
            dr.ellipse([cx - re, cy - re, cx + re, cy + re], outline=(165, 232, 255, int((230 if bf == 0 else 185) * (1.0 - ue))), width=4 if bf == 0 else 3)

    # Corner minimalist HUD brackets + telemetry (matching v3 kinetic PV aesthetic)
    m = 30
    hc = (165, 224, 255, 120)
    for (x0, y0, dx, dy) in [(m, m, 24, 24), (W-m, m, -24, 24), (m, H-m, 24, -24), (W-m, H-m, -24, -24)]:
        dr.line([(x0, y0), (x0 + dx, y0)], fill=hc, width=2)
        dr.line([(x0, y0), (x0, y0 + dy)], fill=hc, width=2)
    f_hud = FNT("anton", 16)
    dr.text((46, 36), "CITY BLUE  //  ACT III", fill=(175, 226, 255, 155), font=f_hud)
    dr.text((W - 148, 36), "100.00%  SYNC", fill=(175, 226, 255, 155), font=f_hud)

    # Diagonal speed-rain streaks
    rng = np.random.default_rng(777)
    for _ in range(54):
        bx, by = rng.uniform(0, W), rng.uniform(0, H)
        spd, ln = rng.uniform(18.0, 34.0), rng.uniform(22.0, 52.0)
        x1 = (bx - fi_local * spd * 0.45) % W
        y1 = (by + fi_local * spd) % H
        dr.line([(x1, y1), (x1 - ln * 0.42, y1 + ln)], fill=(190, 234, 255, 82), width=1)

    # Kinetic top chant: "TU  TU  TI  LI  LA" with crisp punchy scale pops!
    chant = [("TU", 5), ("TU", 9), ("TI", 12), ("LI", 16), ("LA", 19)]
    f_ch = FNT("anton", 42)
    total_w = sum(measure_ink(w, f_ch, 2.5)[0] for w, _ in chant) + 32.0 * (len(chant) - 1)
    cx_t = 474.0 - total_w * 0.5
    for w_txt, wf in chant:
        ww = measure_ink(w_txt, f_ch, 2.5)[0]
        if fi_local >= wf:
            u = e_expo(pr(fi_local, wf, 1.5))
            sc_c = lerp(1.38, 1.0, u)
            mc = build_subpixel_mask(w_txt, cx_t + ww * 0.5, 126.0, f_ch, tracking=2.5, aspect_x=sc_c, aspect_y=sc_c, align="center")
            col = PURE_WHITE if (fi_local - wf) < 5 else (160, 226, 255)
            if (fi_local - wf) < 3:
                add_chromatic_split(canvas, mc, shift=lerp(10.0, 2.0, (fi_local - wf) / 3.0), alpha=0.75, col_l=ROSE_RED, col_r=ICE_CYAN)
            composite_solid(canvas, mc, col, alpha=0.98 * lerp(0.8, 1.0, u), shadow_a=0.50, halo_rad=5.0, halo_a=0.30)
        cx_t += ww + 32.0

    # GIANT "MOON" slams in INSTANTLY on F102 (fi_local=0..15), pulsing on F107 (fi_local=5, bass=585), clearing at F118 (fi_local=16) for TU TU TI LI LA!
    if fi_local < 30:
        um = e_expo(pr(fi_local, 0, 2.0))
        m_fade = 1.0 - pr(fi_local, 27.0, 3.0)
        m_pulse = 1.0 + 0.07 * (1.0 - e_expo(pr(fi_local, 5, 4.0))) if fi_local >= 5 else 1.0
        sc_m = lerp(1.30, 1.0, um) * m_pulse
        mm = build_subpixel_mask("MOON", cx, 415.0, FNT("anton", 215), tracking=12.0, aspect_x=sc_m, aspect_y=sc_m, align="center")
        if fi_local <= 3 or (5 <= fi_local <= 8):
            sh_m = lerp(18.0, 2.0, pr(fi_local, 0 if fi_local <= 3 else 5, 3.0))
            add_chromatic_split(canvas, mm, shift=sh_m, alpha=0.86 * m_fade, col_l=ROSE_RED, col_r=ICE_CYAN)
        composite_solid(canvas, mm, PURE_WHITE, alpha=0.99 * lerp(0.90, 1.0, um) * m_fade, shadow_a=0.65, halo_rad=12.0, halo_a=0.45, glow_col=ICE_CYAN, glow_rad=24.0, glow_a=0.38)

    # Beat pulse on F156 (fi_local=36)
    pulse = 1.0 + 0.085 * (1.0 - e_expo(pr(fi_local, 53, 4.0))) if fi_local >= 53 else 1.0

    # "CITY" slams in on fi_local=8 (F128, BASS=221.8!)
    if fi_local >= 32:
        u = e_expo(pr(fi_local, 32, 1.5))
        sc = lerp(1.34, 1.0, u) * pulse
        m_city = build_subpixel_mask("CITY", 474.0, 312.0, FNT("anton", 184), tracking=7.0, aspect_x=sc, aspect_y=sc, align="center")
        if (32 <= fi_local <= 35) or (53 <= fi_local <= 56):
            sh = lerp(18.0, 2.0, pr(fi_local, 32 if fi_local <= 35 else 53, 3.0))
            add_chromatic_split(canvas, m_city, shift=sh, alpha=0.84, col_l=ROSE_RED, col_r=ICE_CYAN)
        composite_solid(canvas, m_city, PURE_WHITE, alpha=0.99 * lerp(0.90, 1.0, u), shadow_a=0.60, halo_rad=10.0, halo_a=0.40, glow_col=ICE_CYAN, glow_rad=20.0, glow_a=0.28)

    # "BLUE" slams in on fi_local=23 (F143, RMS=0.594!)
    if fi_local >= 39:
        u = e_expo(pr(fi_local, 39, 1.5))
        sc = lerp(1.32, 1.0, u) * pulse
        m_blue = build_subpixel_mask("BLUE", 474.0, 502.0, FNT("anton", 184), tracking=7.0, aspect_x=sc, aspect_y=sc, align="center")
        if (39 <= fi_local <= 42) or (53 <= fi_local <= 56):
            sh = lerp(18.0, 2.0, pr(fi_local, 39 if fi_local <= 42 else 53, 3.0))
            add_chromatic_split(canvas, m_blue, shift=sh, alpha=0.80, col_l=PURE_WHITE, col_r=ROSE_RED)
        composite_solid(canvas, m_blue, SKY_BLUE, alpha=0.99 * lerp(0.90, 1.0, u), shadow_a=0.60, halo_rad=10.0, halo_a=0.40, glow_col=SKY_BLUE, glow_rad=22.0, glow_a=0.38)
        # Signature red dot accent + crisp horizontal divider
        bw = 440.0 * e_expo(pr(fi_local, 39, 2.5))
        dr.line([(474.0 - bw * 0.5, 330), (474.0 + bw * 0.5, 330)], fill=(210, 244, 255, 225), width=3)
        dr.ellipse([474.0 + 205, 342, 474.0 + 223, 360], fill=(242, 48, 86, 255))

    rgb = np.asarray(canvas.convert("RGB"), dtype=np.uint8)
    # Kinetic zoom-slam on F116 entry (fi_local=0..5) pivoted on EXACT moon center (474, 308)!
    if fi_local < 6:
        uz = e_expo(fi_local / 5.0)
        sc_z = lerp(1.22, 1.0, uz)
        Mz = np.array([[sc_z, 0.0, (1.0 - sc_z) * 474.0], [0.0, sc_z, (1.0 - sc_z) * 308.0]], dtype=np.float32)
        rgb = cv2.warpAffine(rgb, Mz, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
    # Apply crisp 3-frame horizontal glitch-slice punch right on F116 Entry (0), CITY (18), BLUE (26), and Beats (32, 40)!
    for bf in (0, 5, 32, 39, 53):
        if bf <= fi_local < bf + 2:
            inten = 1.0 - (fi_local - bf) / 2.0
            rgb = apply_glitch_slices(rgb, intensity=inten * (1.05 if bf == 0 else 0.85), seed=fi_local * 31 + bf)
    return rgb

def main():
    sp.run([
        FF, "-y", "-v", "error",
        "-ss", f"{T_START:.6f}", "-t", f"{N_TOTAL / FPS:.6f}",
        "-i", str(MASTER_AV),
        "-vn", "-ac", "2", "-ar", "48000", str(TEMP_WAV)
    ], check=True)

    raw1 = load_upscaled_rgb(RAW_VID1)
    raw2 = load_upscaled_rgb(RAW_VID2)
    raw_frames = list(raw1[:75])
    for k, u in enumerate([0.25, 0.50, 0.75]):
        raw_frames.append(cv2.addWeighted(raw1[75 + k], 1.0 - u, raw2[75 + k], u, 0))
    raw_frames.extend(raw2[78:])
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    out_frames = []
    for fi in range(N_TOTAL):
        if fi < 102:
            f_vid = sample_dis_flow(raw_frames, map_out_to_raw(fi), dis)
            f_vid = apply_beat_camera(f_vid, fi)
            base = Image.fromarray(f_vid, "RGB").convert("RGBA")
            base.alpha_composite(render_dive_and_epic_moon_overlay(fi))
            fr = np.asarray(base.convert("RGB"), dtype=np.uint8)
        else:
            # Exact 0-frame hard cut on F136 (156.05s) right as 'City blue' hits!
            fr = render_cityblue_high_energy(fi - 102)
        out_frames.append(fr)

    cmd = [
        FF, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", f"{FPS:.6f}", "-i", "-",
        "-i", str(TEMP_WAV), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-shortest",
        "-movflags", "+faststart", str(OUT_MP4),
    ]
    proc = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.PIPE)
    for fr in out_frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    assert rc == 0, f"FFmpeg failed ({rc}):\n{err}"
    print(f"SUCCESS -> {OUT_MP4} ({OUT_MP4.stat().st_size/1024:.1f} KB, {N_TOTAL}f, {N_TOTAL/FPS:.3f}s)")

    picks = [
        (15,  "F015 DIVE (Restrained + Beat Snap)"),
        (58,  "F058 STAY (Wave Breakthrough!)"),
        (92,  "F092 Restrained Lead-in Before MOON"),
        (101, "F101 Last Frame of Moon Bus"),
        (102, "F102 INSTANT MOON CUT!! (0f Delay)"),
        (134, "F134 CITY!! (1.5f Razor Snap)"),
        (141, "F141 BLUE!! (1.5f Razor Snap)"),
        (155, "F155 Final Beat Shockwave"),
    ]
    tw, th, pad = 480, 270, 24
    sheet = Image.new("RGB", (tw * 4, (th + pad) * 2), (12, 12, 16))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.load_default()
    for idx, (qf, lbl) in enumerate(picks):
        r, c = divmod(idx, 4)
        x0, y0 = c * tw, r * (th + pad)
        sd.text((x0 + 8, y0 + 5), lbl, fill=(248, 240, 215), font=lf)
        sheet.paste(Image.fromarray(out_frames[qf]).resize((tw, th), Image.Resampling.LANCZOS), (x0, y0 + pad))
    sheet.save(OUT_QC, quality=92)
    print(f"Saved QC -> {OUT_QC}")

if __name__ == "__main__":
    main()

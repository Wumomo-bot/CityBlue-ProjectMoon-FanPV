import math
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

SRC_MP4  = Path(r"E:\CityBlue_Work\CityBlue_Don_Sancho\CityBlue_Don_Sancho_Full_v4_TrueFlashback.mp4")
WORK     = Path(r"E:\CityBlue_Work\CityBlue_Don_Sancho")
OUT_MP4  = WORK / "CityBlue_Don_Sancho_Full_v4_Subtitled_v5_TruthLocked.mp4"
QC_JPG   = WORK / "CityBlue_Don_Sancho_Full_v4_Subtitled_v5_TruthLocked_QC.jpg"
FONT_DIR = Path(r"E:\CityBlue_Work\CityBlue_Ishmael_Harpoon_Previz\_fonts")

FF = get_ffmpeg_exe()
SS = 1  # Native 1280x720 with FreeType 8-bit AA + INTER_CUBIC sub-pixel warp

WHITE       = (255, 255, 255)
CREAM       = (252, 245, 230)
CRIMSON     = (242, 34, 62)    # Canto VII signature crimson
DON_GOLD    = (255, 210, 56)   # Signature Don Quixote gold (F in FEARLESS, DREAMS)
ICE_BLUE    = (120, 224, 255)  # Bari moonlight accent
CYAN_GLITCH = (70, 240, 255)
MAG_GLITCH  = (255, 42, 110)

# Strictly unified 2-font system matching Yi Sang, Heathcliff, and Rodion-Sinclair!
FONT_PATHS = {
    "anton": str(FONT_DIR / "Anton.ttf"),
    "ital":  str(FONT_DIR / "PlayfairDisplay-BlackItalic.ttf"),
}
_FC = {}

def FNT(key, px_1x):
    sz = max(8, int(round(px_1x * SS)))
    k = (key, sz)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(FONT_PATHS[key], sz)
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

def measure_ink(text, font, tracking_1x=0.0):
    tr = tracking_1x * SS
    x = 0.0
    min_y, max_y = 10**9, -10**9
    for i, ch in enumerate(text):
        bb = font.getbbox(ch)
        if bb:
            min_y = min(min_y, bb[1])
            max_y = max(max_y, bb[3])
        x += font.getlength(ch) + (tr if i < len(text) - 1 else 0.0)
    if min_y > max_y:
        min_y, max_y = 0, font.size
    return x, min_y, max_y

def build_baseline_mask(W2, H2, text, x_1x, baseline_y_1x, font, tracking_1x=0.0, align="left"):
    w2, _, _ = measure_ink(text, font, tracking_1x)
    ascent, _ = font.getmetrics()
    x = x_1x * SS
    cx = x - w2 * 0.5 if align == "center" else (x - w2 if align == "right" else x)
    draw_y = baseline_y_1x * SS - ascent
    mask = Image.new("L", (W2, H2), 0)
    md = ImageDraw.Draw(mask)
    tr = tracking_1x * SS
    for ch in text:
        md.text((round(cx), round(draw_y)), ch, font=font, fill=255)
        cx += font.getlength(ch) + tr
    return np.asarray(mask, dtype=np.uint8), w2 / SS

def build_subpixel_mask(W2, H2, text, x_1x, y_ref_1x, font, tracking_1x=0.0, align="center", valign="bottom", aspect_x=1.0, aspect_y=1.0):
    w2, min_y, max_y = measure_ink(text, font, tracking_1x)
    ink_h = max_y - min_y
    scaled_w = w2 * aspect_x
    scaled_h = ink_h * aspect_y

    if valign == "bottom":
        y_top_1x = y_ref_1x - (scaled_h / SS)
    elif valign == "center":
        y_top_1x = y_ref_1x - (scaled_h / SS) * 0.5
    else:
        y_top_1x = y_ref_1x

    pad = 24
    cw = max(4, int(math.ceil(w2)) + pad * 2)
    ch = max(4, int(math.ceil(ink_h)) + pad * 2)
    tmp = Image.new("L", (cw, ch), 0)
    td = ImageDraw.Draw(tmp)
    cx = float(pad)
    draw_y = float(pad) - min_y
    tr = tracking_1x * SS
    for ch_s in text:
        td.text((cx, draw_y), ch_s, font=font, fill=255)
        cx += font.getlength(ch_s) + tr
    src = np.asarray(tmp, dtype=np.uint8)

    src_ax = (pad + w2) if align == "right" else ((pad + w2 * 0.5) if align == "center" else float(pad))
    tx = x_1x * SS - aspect_x * src_ax
    ty = y_top_1x * SS - aspect_y * pad
    M = np.array([[aspect_x, 0.0, tx], [0.0, aspect_y, ty]], dtype=np.float32)
    warped = cv2.warpAffine(src, M, (W2, H2), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return warped, scaled_w / SS, scaled_h / SS

def build_split_color_word_masks(W2, H2, segments, x_1x, y_ref_1x, font, tracking_1x=0.0, align="center", valign="bottom", aspect_x=1.0, aspect_y=1.0):
    full_text = "".join(s for s, _ in segments)
    w2, min_y, max_y = measure_ink(full_text, font, tracking_1x)
    ink_h = max_y - min_y
    scaled_w = w2 * aspect_x
    scaled_h = ink_h * aspect_y

    if valign == "bottom":
        y_top_1x = y_ref_1x - (scaled_h / SS)
    elif valign == "center":
        y_top_1x = y_ref_1x - (scaled_h / SS) * 0.5
    else:
        y_top_1x = y_ref_1x

    pad = 24
    cw = max(4, int(math.ceil(w2)) + pad * 2)
    ch = max(4, int(math.ceil(ink_h)) + pad * 2)
    draw_y = float(pad) - min_y
    tr = tracking_1x * SS

    src_ax = (pad + w2) if align == "right" else ((pad + w2 * 0.5) if align == "center" else float(pad))
    tx = x_1x * SS - aspect_x * src_ax
    ty = y_top_1x * SS - aspect_y * pad
    M = np.array([[aspect_x, 0.0, tx], [0.0, aspect_y, ty]], dtype=np.float32)

    cx = float(pad)
    out = []
    full_mask = np.zeros((H2, W2), dtype=np.uint8)
    for seg_text, col in segments:
        tmp = Image.new("L", (cw, ch), 0)
        td = ImageDraw.Draw(tmp)
        for ch_s in seg_text:
            td.text((cx, draw_y), ch_s, font=font, fill=255)
            cx += font.getlength(ch_s) + tr
        warped = cv2.warpAffine(np.asarray(tmp, dtype=np.uint8), M, (W2, H2),
                                flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        out.append((warped, col))
        full_mask = np.maximum(full_mask, warped)
    return out, full_mask, scaled_w / SS, scaled_h / SS

def h_blur_mask(mask_u8, radius_1x):
    r = int(round(radius_1x * SS))
    if r <= 1:
        return mask_u8
    return cv2.blur(mask_u8, (r * 2 + 1, 1))

def fast_blur_u8(mask_u8, rad_1x):
    r = rad_1x * SS
    if r < 0.5:
        return mask_u8
    h, w = mask_u8.shape
    small = cv2.resize(mask_u8, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    sig = max(0.5, r * 0.5)
    k = int(round(sig * 3.0)) * 2 + 1
    blurred = cv2.GaussianBlur(small, (k, k), sig)
    return cv2.resize(blurred, (w, h), interpolation=cv2.INTER_LINEAR)

def mask_to_hollow_rgba(mask_u8, stroke_1x=3.0, col_rgb=WHITE, alpha=1.0, shadow_alpha=0.65):
    a = cl(alpha)
    if a <= 0.005 or mask_u8.max() < 4:
        return Image.new("RGBA", (mask_u8.shape[1], mask_u8.shape[0]), (0, 0, 0, 0))
    k = max(2, int(round(stroke_1x * SS)))
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2 + 1, k * 2 + 1))
    ring = cv2.subtract(mask_u8, cv2.erode(mask_u8, kern))
    H2, W2 = mask_u8.shape
    base_im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    if shadow_alpha > 0.01:
        sh = np.roll(np.roll(ring, int(round(2.0 * SS)), axis=1), int(round(3.0 * SS)), axis=0)
        sh_np = np.zeros((H2, W2, 4), dtype=np.uint8)
        sh_np[:, :, 0], sh_np[:, :, 1], sh_np[:, :, 2] = 6, 4, 8
        sh_np[:, :, 3] = np.clip(sh.astype(np.float32) * shadow_alpha * a, 0, 255).astype(np.uint8)
        base_im = Image.fromarray(sh_np, "RGBA")
    fg = np.zeros((H2, W2, 4), dtype=np.uint8)
    fg[:, :, 0], fg[:, :, 1], fg[:, :, 2] = col_rgb[0], col_rgb[1], col_rgb[2]
    fg[:, :, 3] = np.clip(ring.astype(np.float32) * a, 0, 255).astype(np.uint8)
    base_im.alpha_composite(Image.fromarray(fg, "RGBA"))
    return base_im

def mask_to_solid_rgba(mask_u8, col_rgb=WHITE, alpha=1.0, shadow_alpha=0.82, halo_rad_1x=0.0, halo_strength=0.0, glow_rgb=None, glow_rad_1x=0.0, glow_strength=0.0):
    a = cl(alpha)
    if a <= 0.005 or mask_u8.max() < 4:
        return Image.new("RGBA", (mask_u8.shape[1], mask_u8.shape[0]), (0, 0, 0, 0))
    H2, W2 = mask_u8.shape
    base_im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    if halo_rad_1x > 0.1 and halo_strength > 0.01:
        h_a = fast_blur_u8(mask_u8, halo_rad_1x)
        ha = np.clip(h_a.astype(np.float32) * halo_strength * a, 0, 255).astype(np.uint8)
        h_np = np.zeros((H2, W2, 4), dtype=np.uint8)
        h_np[:, :, 0], h_np[:, :, 1], h_np[:, :, 2], h_np[:, :, 3] = 6, 3, 8, ha
        base_im.alpha_composite(Image.fromarray(h_np, "RGBA"))
    if glow_rgb is not None and glow_rad_1x > 0.1 and glow_strength > 0.01:
        g_a = fast_blur_u8(mask_u8, glow_rad_1x)
        ga = np.clip(g_a.astype(np.float32) * glow_strength * a, 0, 255).astype(np.uint8)
        g_np = np.zeros((H2, W2, 4), dtype=np.uint8)
        g_np[:, :, 0], g_np[:, :, 1], g_np[:, :, 2], g_np[:, :, 3] = glow_rgb[0], glow_rgb[1], glow_rgb[2], ga
        base_im.alpha_composite(Image.fromarray(g_np, "RGBA"))
    if shadow_alpha > 0.01:
        sh = np.roll(np.roll(mask_u8, int(round(3.0 * SS)), axis=1), int(round(4.5 * SS)), axis=0)
        sh_np = np.zeros((H2, W2, 4), dtype=np.uint8)
        sh_np[:, :, 0], sh_np[:, :, 1], sh_np[:, :, 2] = 6, 3, 8
        sh_np[:, :, 3] = np.clip(sh.astype(np.float32) * shadow_alpha * a, 0, 255).astype(np.uint8)
        base_im.alpha_composite(Image.fromarray(sh_np, "RGBA"))
    fg = np.zeros((H2, W2, 4), dtype=np.uint8)
    fg[:, :, 0], fg[:, :, 1], fg[:, :, 2] = col_rgb[0], col_rgb[1], col_rgb[2]
    fg[:, :, 3] = np.clip(mask_u8.astype(np.float32) * a, 0, 255).astype(np.uint8)
    base_im.alpha_composite(Image.fromarray(fg, "RGBA"))
    return base_im

def add_chromatic_split(dst, mask_u8, shift_1x=9.0, alpha=0.78, col_l=CRIMSON, col_r=ICE_BLUE):
    a = cl(alpha)
    if a <= 0.01 or mask_u8.max() < 4:
        return
    H2, W2 = mask_u8.shape
    sh = int(round(shift_1x * SS))
    c_l = np.roll(mask_u8, -sh, axis=1)
    c_r = np.roll(mask_u8, +sh, axis=1)
    for ch_m, col in [(c_l, col_l), (c_r, col_r)]:
        lay = np.zeros((H2, W2, 4), dtype=np.uint8)
        lay[:, :, 0], lay[:, :, 1], lay[:, :, 2] = col[0], col[1], col[2]
        lay[:, :, 3] = np.clip(ch_m.astype(np.float32) * a, 0, 255).astype(np.uint8)
        dst.alpha_composite(Image.fromarray(lay, "RGBA"))


def render_overlay_frame(fi, W, H):
    W2, H2 = W * SS, H * SS
    canvas = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))

    # =========================================================================
    # PHRASE 1 (F009 - F042): Pure 2-font right-stage monumental typography
    # "THE" -> "The / TRUTH" -> "The truth / IS" (Zero HUD lines or mono tags!)
    # =========================================================================
    if 13 <= fi <= 42:
        fade_out = 1.0 - pr(fi, 40, 2.5)

        # Beat 1a: F009 - F014 -> Giant RGB-glitch "THE"
        if 13 <= fi <= 17:
            u = e_expo(pr(fi, 13, 3))
            sc = lerp(1.18, 1.00, u)
            m_the, _, _ = build_subpixel_mask(W2, H2, "THE", 990, 442, FNT("anton", 136),
                                              tracking_1x=4.0, align="center", valign="bottom", aspect_x=sc, aspect_y=sc)
            glitch_s = lerp(14.0, 4.0, pr(fi, 13, 4))
            add_chromatic_split(canvas, m_the, shift_1x=glitch_s, alpha=0.85, col_l=MAG_GLITCH, col_r=CYAN_GLITCH)
            canvas.alpha_composite(mask_to_solid_rgba(m_the, col_rgb=WHITE, alpha=0.98, shadow_alpha=0.85))

        # Beat 1b: F015 - F027 -> Italic "The" + MASSIVE split-color "TRUTH"
        elif 18 <= fi <= 27:
            m_sub, _ = build_baseline_mask(W2, H2, "The", 988, 316, FNT("ital", 32), tracking_1x=0.8, align="center")
            canvas.alpha_composite(mask_to_solid_rgba(m_sub, col_rgb=CREAM, alpha=0.92, shadow_alpha=0.80, halo_rad_1x=5.0, halo_strength=0.45))

            u = e_expo(pr(fi, 18, 3))
            sc = lerp(1.16, 1.00, u)
            segs, m_full, _, _ = build_split_color_word_masks(
                W2, H2, [("TRUTH", WHITE)],
                988, 486, FNT("anton", 148), tracking_1x=2.5, align="center", valign="bottom", aspect_x=sc, aspect_y=sc
            )
            blur_r = lerp(22.0, 0.0, pr(fi, 18, 3.0))
            if fi <= 20:
                m_echo, _, _ = build_subpixel_mask(W2, H2, "TRUTH", 988, 486, FNT("anton", 148),
                                                   tracking_1x=2.5, align="center", valign="bottom",
                                                   aspect_x=sc * 1.07, aspect_y=sc * 1.07)
                canvas.alpha_composite(mask_to_hollow_rgba(m_echo, stroke_1x=2.5, col_rgb=CRIMSON, alpha=0.55 * (1.0 - pr(fi, 18, 3))))
                add_chromatic_split(canvas, h_blur_mask(m_full, blur_r * 0.6), shift_1x=lerp(11.0, 2.0, pr(fi, 18, 3)), alpha=0.75)

            for sm, scol in segs:
                sm_b = h_blur_mask(sm, blur_r) if blur_r > 1.2 else sm
                canvas.alpha_composite(mask_to_solid_rgba(
                    sm_b, col_rgb=scol, alpha=0.98, shadow_alpha=0.88, halo_rad_1x=6.0, halo_strength=0.42
                ))

        # Beat 1c: F028 - F042 -> Italic "The truth" + GIGANTIC split-color "IS"
        elif 28 <= fi <= 42:
            m_sub, _ = build_baseline_mask(W2, H2, "The truth", 985, 286, FNT("ital", 32), tracking_1x=0.6, align="center")
            canvas.alpha_composite(mask_to_solid_rgba(m_sub, col_rgb=CREAM, alpha=0.94 * fade_out, shadow_alpha=0.80, halo_rad_1x=5.0, halo_strength=0.45))

            u = e_expo(pr(fi, 28, 3.5))
            sc = lerp(1.18, 1.00, u)
            segs, m_full, _, _ = build_split_color_word_masks(
                W2, H2, [("IS", WHITE)],
                985, 566, FNT("anton", 236), tracking_1x=6.0, align="center", valign="bottom", aspect_x=sc, aspect_y=sc
            )
            if fi <= 30:
                add_chromatic_split(canvas, m_full, shift_1x=lerp(12.0, 2.0, pr(fi, 28, 3)), alpha=0.75, col_l=CRIMSON, col_r=CYAN_GLITCH)
            for sm, scol in segs:
                canvas.alpha_composite(mask_to_solid_rgba(
                    sm, col_rgb=scol, alpha=0.98 * fade_out, shadow_alpha=0.88,
                    halo_rad_1x=7.0, halo_strength=0.45,
                    glow_rgb=(CRIMSON if scol == CRIMSON else None), glow_rad_1x=12.0, glow_strength=0.35
                ))

    # =========================================================================
    # PHRASE 2 (F043 - F063): Pure 2-font kinetic build "I wanna BE"
    # Playfair italic "I wanna" -> Anton crimson punch "BE" (Zero HUD rails!)
    # =========================================================================
    if 43 <= fi <= 63:
        fade_out = 1.0 - pr(fi, 61, 2.5)
        f_it = FNT("ital", 44)
        base_y = 640.0

        # Word 1: "I" (F043) - Don-Gold italic
        u1 = e_expo(pr(fi, 43, 3))
        m_i, w_i = build_baseline_mask(W2, H2, "I", 56 - lerp(14, 0, u1), base_y, f_it, align="left")
        canvas.alpha_composite(mask_to_solid_rgba(m_i, col_rgb=DON_GOLD, alpha=u1 * fade_out, shadow_alpha=0.88, halo_rad_1x=5.0, halo_strength=0.45))

        # Word 2: "wanna" (F048) - stark white italic slide
        if fi >= 48:
            u2 = e_expo(pr(fi, 48, 3))
            x_w = 56 + w_i + 14 - lerp(28, 0, u2)
            m_w, w_w = build_baseline_mask(W2, H2, "wanna", x_w, base_y, f_it, tracking_1x=0.5, align="left")
            br = lerp(12.0, 0.0, pr(fi, 48, 2.5))
            m_wb = h_blur_mask(m_w, br) if br > 1.0 else m_w
            canvas.alpha_composite(mask_to_solid_rgba(m_wb, col_rgb=WHITE, alpha=u2 * fade_out, shadow_alpha=0.88, halo_rad_1x=5.0, halo_strength=0.45))

            # Word 3: "BE" (F056) - Anton crimson punch right into FEARLESS!
            if fi >= 56:
                u3 = e_expo(pr(fi, 56, 3))
                x_b = 56 + w_i + 14 + w_w + 18
                sc3 = lerp(1.22, 1.00, u3)
                m_b, _, _ = build_subpixel_mask(W2, H2, "BE", x_b, base_y + 2, FNT("anton", 76),
                                                tracking_1x=2.0, align="left", valign="bottom", aspect_x=sc3, aspect_y=sc3)
                if fi <= 58:
                    add_chromatic_split(canvas, m_b, shift_1x=lerp(9.0, 2.0, pr(fi, 56, 3)), alpha=0.75)
                canvas.alpha_composite(mask_to_solid_rgba(
                    m_b, col_rgb=CRIMSON, alpha=u3 * fade_out, shadow_alpha=0.90,
                    halo_rad_1x=6.0, halo_strength=0.48,
                    glow_rgb=CRIMSON, glow_rad_1x=10.0, glow_strength=0.38
                ))

    # =========================================================================
    # PHRASE 3 (F064 - F098): "I wanna be / FEARLESS"
    # Pure 2-font poster slam! Gold "F" + White "EARLESS" (Zero vector lasers!)
    # =========================================================================
    if 64 <= fi <= 98:
        fade_out = 1.0 - pr(fi, 95, 3.5)

        # Unified Playfair italic subhead "I wanna be"
        u_sub = e_expo(pr(fi, 64, 4))
        m_sub, _ = build_baseline_mask(W2, H2, "I wanna be", 640, 536 + lerp(10, 0, u_sub),
                                       FNT("ital", 32), tracking_1x=0.6, align="center")
        canvas.alpha_composite(mask_to_solid_rgba(m_sub, col_rgb=WHITE, alpha=0.94 * u_sub * fade_out, shadow_alpha=0.88, halo_rad_1x=5.0, halo_strength=0.48))

        u_slam = e_expo(pr(fi, 64, 3.5))
        u_lock = e_expo(pr(fi, 71, 6.0))
        sc = lerp(1.18, 1.00, u_slam) if fi < 71 else lerp(1.06, 1.02, u_lock)

        segs, m_full, _, _ = build_split_color_word_masks(
            W2, H2, [("FEARLESS", WHITE)],
            640, 688, FNT("anton", 144), tracking_1x=3.5, align="center", valign="bottom", aspect_x=sc, aspect_y=sc
        )

        # F064-F066: Horizontal velocity-blur impact slam!
        if fi <= 66:
            br = lerp(26.0, 0.0, pr(fi, 64, 3.0))
            add_chromatic_split(canvas, h_blur_mask(m_full, br * 0.5), shift_1x=lerp(12.0, 2.0, pr(fi, 64, 3)), alpha=0.80)
            for sm, scol in segs:
                canvas.alpha_composite(mask_to_solid_rgba(
                    h_blur_mask(sm, br), col_rgb=scol, alpha=0.98, shadow_alpha=0.85
                ))
        # F071-F074: Electrified HOLLOW outline + Crimson/Cyan chromatic split on crouch-lock snare!
        elif 71 <= fi <= 74:
            add_chromatic_split(canvas, m_full, shift_1x=lerp(11.0, 4.0, pr(fi, 71, 3.5)), alpha=0.88, col_l=CRIMSON, col_r=CYAN_GLITCH)
            canvas.alpha_composite(mask_to_hollow_rgba(m_full, stroke_1x=4.0, col_rgb=WHITE, alpha=0.98, shadow_alpha=0.75))
        else:
            for sm, scol in segs:
                canvas.alpha_composite(mask_to_solid_rgba(
                    sm, col_rgb=scol, alpha=0.98 * fade_out, shadow_alpha=0.88,
                    halo_rad_1x=7.0, halo_strength=0.48,
                    glow_rgb=(DON_GOLD if scol == DON_GOLD else None), glow_rad_1x=12.0, glow_strength=0.35
                ))

    # =========================================================================
    # PHRASE 4 (F099 - F137): "Not afraid to say / I LOVE YOU"
    # Pure 2-font hero lockup, monumental Crimson LOVE on 11 Sinners bloom!
    # =========================================================================
    if 99 <= fi <= 137:
        fade_out = 1.0 - pr(fi, 134, 3.5)

        f_top = FNT("ital", 38)
        top_words = [("Not", 99), ("afraid", 104), ("to", 109), ("say", 114)]
        sp_w = f_top.getlength(" ") / SS
        widths = [measure_ink(w, f_top, 0.5)[0] / SS for w, _ in top_words]
        total_w = sum(widths) + sp_w * (len(top_words) - 1)
        cx = 640.0 - total_w * 0.5
        base_top = 572.0
        for idx, (w, wf) in enumerate(top_words):
            if fi >= wf:
                u = e_expo(pr(fi, wf, 3.0))
                mw, _ = build_baseline_mask(W2, H2, w, cx, base_top + lerp(10.0, 0.0, u), f_top, tracking_1x=0.5, align="left")
                canvas.alpha_composite(mask_to_solid_rgba(mw, col_rgb=WHITE, alpha=u * fade_out, shadow_alpha=0.88, halo_rad_1x=5.0, halo_strength=0.45))
            cx += widths[idx] + sp_w

        if fi >= 119:
            f_hero = FNT("anton", 118)
            w_i, _, _ = measure_ink("I", f_hero, 2.0)
            w_l, _, _ = measure_ink("LOVE", f_hero, 2.5)
            w_y, _, _ = measure_ink("YOU", f_hero, 2.5)
            gap = 26.0
            tot = (w_i + w_l + w_y) / SS + gap * 2.0
            x_i = 640.0 - tot * 0.5
            x_l = x_i + w_i / SS + gap
            x_y = x_l + w_l / SS + gap
            y_bot = 696.0

            ui = e_expo(pr(fi, 119, 2.5))
            mi, _, _ = build_subpixel_mask(W2, H2, "I", x_i, y_bot, f_hero, tracking_1x=2.0, align="left", valign="bottom")
            canvas.alpha_composite(mask_to_solid_rgba(mi, col_rgb=WHITE, alpha=ui * fade_out, shadow_alpha=0.88, halo_rad_1x=6.0, halo_strength=0.48))

            if fi >= 120:
                ul = e_expo(pr(fi, 120, 3.5))
                scl = lerp(1.20, 1.03, ul)
                ml, _, _ = build_subpixel_mask(W2, H2, "LOVE", x_l + (w_l / SS) * 0.5, y_bot + 2, f_hero,
                                               tracking_1x=2.5, align="center", valign="bottom", aspect_x=scl, aspect_y=scl)
                br = lerp(20.0, 0.0, pr(fi, 120, 3.0))
                ml_b = h_blur_mask(ml, br) if br > 1.2 else ml
                if fi <= 123:
                    add_chromatic_split(canvas, ml_b, shift_1x=lerp(11.0, 2.0, pr(fi, 120, 3.5)), alpha=0.80, col_l=CRIMSON, col_r=DON_GOLD)
                canvas.alpha_composite(mask_to_solid_rgba(
                    ml_b, col_rgb=CRIMSON, alpha=0.98 * fade_out, shadow_alpha=0.90,
                    halo_rad_1x=7.0, halo_strength=0.52,
                    glow_rgb=CRIMSON, glow_rad_1x=14.0, glow_strength=0.45
                ))

            if fi >= 127:
                uy = e_expo(pr(fi, 127, 3.0))
                scy = lerp(1.14, 1.00, uy)
                my, _, _ = build_subpixel_mask(W2, H2, "YOU", x_y, y_bot, f_hero,
                                               tracking_1x=2.5, align="left", valign="bottom", aspect_x=scy, aspect_y=scy)
                if fi <= 129:
                    add_chromatic_split(canvas, my, shift_1x=lerp(8.0, 2.0, pr(fi, 127, 2.5)), alpha=0.65)
                canvas.alpha_composite(mask_to_solid_rgba(my, col_rgb=WHITE, alpha=uy * fade_out, shadow_alpha=0.88, halo_rad_1x=6.0, halo_strength=0.48))

    # =========================================================================
    # PHRASE 5 (F148 - F201): FLASHBACK LETTERBOX BREAKOUT (Zero HUD tags!)
    # "Not ashamed of" -> GIANT DON-GOLD "DREAMS" breaking out of 74px bar
    # + overlapping Playfair italic "I pursued" on bottom-right corner!
    # =========================================================================
    if 148 <= fi <= 201:
        if fi < 170:
            f_it = FNT("ital", 34)
            words_pre = [("Not", 148), ("ashamed", 155), ("of", 163)]
            sp_w = f_it.getlength(" ") / SS
            ws = [measure_ink(w, f_it, 0.4)[0] / SS for w, _ in words_pre]
            tot = sum(ws) + sp_w * (len(words_pre) - 1)
            cx = 640.0 - tot * 0.5
            for idx, (w, wf) in enumerate(words_pre):
                if fi >= wf:
                    u = e_expo(pr(fi, wf, 3.0))
                    mw, _ = build_baseline_mask(W2, H2, w, cx, 694 + lerp(10, 0, u), f_it, tracking_1x=0.4, align="left")
                    canvas.alpha_composite(mask_to_solid_rgba(mw, col_rgb=CREAM, alpha=u, shadow_alpha=0.0))
                cx += ws[idx] + sp_w
        else:
            u_shift = e_expo(pr(fi, 170, 3.5))
            m_pre, _ = build_baseline_mask(W2, H2, "Not ashamed of", 432, lerp(612, 594, u_shift),
                                           FNT("ital", 32), tracking_1x=0.4, align="left")
            canvas.alpha_composite(mask_to_solid_rgba(m_pre, col_rgb=CREAM, alpha=0.95, shadow_alpha=0.92, halo_rad_1x=6.0, halo_strength=0.55))

            ud = e_expo(pr(fi, 170, 3.5))
            pulse = 1.0 + 0.035 * (1.0 - e_expo(pr(fi, 184, 5.0))) if fi >= 184 else 1.0
            scd = lerp(1.18, 1.00, ud) * pulse
            md, _, _ = build_subpixel_mask(W2, H2, "DREAMS", 632, 712, FNT("anton", 124),
                                           tracking_1x=3.0, align="center", valign="bottom", aspect_x=scd, aspect_y=scd)

            br = lerp(30.0, 0.0, pr(fi, 170, 4.0))
            md_b = h_blur_mask(md, br) if br > 1.2 else md
            if fi <= 175:
                add_chromatic_split(canvas, md_b, shift_1x=lerp(16.0, 2.0, pr(fi, 170, 5.0)),
                                    alpha=0.88, col_l=CRIMSON, col_r=ICE_BLUE)
            canvas.alpha_composite(mask_to_solid_rgba(
                md_b, col_rgb=DON_GOLD, alpha=0.99, shadow_alpha=0.95,
                halo_rad_1x=8.0, halo_strength=0.60,
                glow_rgb=DON_GOLD, glow_rad_1x=14.0, glow_strength=0.38
            ))

            if fi >= 184:
                up = e_expo(pr(fi, 184, 4.0))
                mp, _ = build_baseline_mask(W2, H2, "I pursued", 765 + lerp(24, 0, up), 707,
                                            FNT("ital", 44), tracking_1x=0.6, align="left")
                if fi <= 187:
                    add_chromatic_split(canvas, mp, shift_1x=lerp(8.0, 1.5, pr(fi, 184, 3.0)),
                                        alpha=0.72, col_l=CRIMSON, col_r=ICE_BLUE)
                canvas.alpha_composite(mask_to_solid_rgba(
                    mp, col_rgb=WHITE, alpha=up, shadow_alpha=0.98,
                    halo_rad_1x=7.0, halo_strength=0.72
                ))

    return canvas if SS == 1 else canvas.resize((W, H), Image.Resampling.LANCZOS)


def sha256_audio(path: Path) -> str:
    p = sp.run([FF, "-v", "error", "-i", str(path), "-map", "0:a:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"],
               capture_output=True, text=True, check=True)
    return p.stdout.strip()


def main():
    cap = cv2.VideoCapture(str(SRC_MP4))
    assert cap.isOpened(), f"Cannot open {SRC_MP4}"
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cap.release()
    N = len(frames)
    print(f"Loaded {SRC_MP4.name}: {W}x{H}, {fps:.3f} fps, {N} frames ({N/fps:.3f}s)")

    cmd = [
        FF, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", f"{fps:.6f}", "-i", "-",
        "-i", str(SRC_MP4),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    proc = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.PIPE)

    qc_specs = [
        (11,  "THE (RGB Glitch)"),
        (15,  "The / TRUTH (Split Crimson Slam)"),
        (28,  "The truth / IS (Giant Split!)"),
        (48,  "I wanna (Unified Italic Build)"),
        (58,  "I wanna BE (Crimson Anton Pop)"),
        (64,  "FEARLESS (Gold-F H-Blur Slam)"),
        (71,  "FEARLESS (Hollow Split Lock)"),
        (82,  "I wanna be / FEARLESS (Solid)"),
        (108, "Not afraid (Old Don OTS)"),
        (120, "I LOVE (Crimson + 11 Sinners!)"),
        (132, "Not afraid to say / I LOVE YOU"),
        (156, "Not ashamed (Clean Bar)"),
        (170, "DREAMS (Breakout Gold Slam!)"),
        (175, "DREAMS (Clash Hold)"),
        (185, "DREAMS + I pursued (Overlap!)"),
        (201, "Final Frame Monument"),
    ]
    qc_map = {}

    for fi in range(N):
        base = Image.fromarray(frames[fi], "RGB").convert("RGBA")
        ov = render_overlay_frame(fi, W, H)
        base.alpha_composite(ov)
        rgb = np.asarray(base.convert("RGB"), dtype=np.uint8)
        proc.stdin.write(rgb.tobytes())
        if any(fi == qf for qf, _ in qc_specs):
            qc_map[fi] = rgb.copy()

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    assert rc == 0, f"FFmpeg failed ({rc}):\n{err}"

    kb = OUT_MP4.stat().st_size / 1024.0
    print(f"SUCCESS -> {OUT_MP4} ({kb:.1f} KB, {N} frames)")

    h_src = sha256_audio(SRC_MP4)
    h_out = sha256_audio(OUT_MP4)
    assert h_src == h_out, f"Audio mismatch! {h_src} vs {h_out}"
    print(f"Audio SHA256 identical: {h_out}")

    tw, th, pad = 480, 270, 26
    sheet = Image.new("RGB", (tw * 4, (th + pad) * 4), (16, 14, 18))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.load_default()
    for idx, (qf, label) in enumerate(qc_specs):
        r, c = divmod(idx, 4)
        x0, y0 = c * tw, r * (th + pad)
        sd.text((x0 + 8, y0 + 5), f"F{qf:03d} {qf/fps:4.2f}s | {label}", fill=(240, 232, 215), font=lf)
        tile = Image.fromarray(qc_map[qf]).resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(tile, (x0, y0 + pad))
    sheet.save(QC_JPG, quality=92)
    print(f"Saved QC -> {QC_JPG}")


if __name__ == "__main__":
    main()

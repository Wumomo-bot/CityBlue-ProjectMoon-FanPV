import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

WORK = Path(r"E:\CityBlue_Work\CityBlue_Act3_Assembly")
WORK.mkdir(parents=True, exist_ok=True)

MASTER_AV = Path(r"D:\360MoveData\Users\whj\Desktop\City blue\City Blue .mp4")
OUT_MP4   = WORK / "CityBlue_Act3_Limbus_All10_Assembly_v4_CompleteInterlude.mp4"
OUT_QC    = WORK / "CityBlue_Act3_Limbus_All10_Assembly_v4_CompleteInterlude_QC.jpg"
TEMP_WAV  = WORK / "_master_audio_1m38s90_to_2m30s385.wav"

FF = get_ffmpeg_exe()
W, H, FPS = 1280, 720, 24.0
T_START = 98.900
T_END   = 150.385
DUR     = T_END - T_START
N_TOTAL = int(round(DUR * FPS))  # 1236 frames (51.500s)

# Exact 16kHz cross-correlation verified timeline entries:
# (label, path, native_t0, seg_start, seg_end)
SEGMENTS = [
    ("01_DanteInterlude", r"E:\CityBlue_Work\CityBlue_Act3_Assembly\CityBlue_Dante_Interlude_v5_Complete.mp4",                    98.900,  98.900, 104.359),
    ("02_Gregor",         r"E:\CityBlue_Work\CityBlue_Gregor_Subtitles\CityBlue_Gregor_Again_S17_ContinuousSwing_AnchoredPV.mp4", 104.359, 104.359, 109.475),
    ("03_RodionSinclair", r"E:\CityBlue_Work\CityBlue_Rodion_Sinclair_Subtitles\CityBlue_Rodion_Sinclair_Subs.mp4",               109.475, 109.475, 114.100),
    ("04_YiSang",         r"E:\CityBlue_Work\CityBlue_YiSang_Subtitles\CityBlue_YiSang_PortalTransition_Subs.mp4",                114.100, 114.100, 118.607),
    ("05_Ishmael",        r"E:\CityBlue_Work\CityBlue_Ishmael_Harpoon_Previz\CityBlue_Ishmael_ItsYou_NaturalRun_v2_AnchoredPV.mp4",118.607, 118.607, 122.187),
    ("06_Heathcliff",     r"E:\CityBlue_Work\CityBlue_Heathcliff_Subtitles\CityBlue_Heathcliff_v3_YouPulse_Final.mp4",            122.187, 122.187, 127.500),
    ("07_DonSancho",      r"E:\CityBlue_Work\CityBlue_Don_Sancho\CityBlue_Don_Sancho_Full_v4_Subtitled_v4_Final.mp4",             127.487, 127.500, 135.907),
    ("08_HongLu",         r"E:\CityBlue_Work\CityBlue_HongLu\CityBlue_HongLu_Full_v1_Subtitled_v6_ExactLyrics.mp4",               135.907, 135.907, 141.077),
    ("09_Ryoshu",         r"E:\CityBlue_Work\CityBlue_Ryoshu\CityBlue_Ryoshu_v16_HighTensionCruel_Final.mp4",                     141.077, 141.077, 145.885),
    ("10_Meursault",      r"E:\CityBlue_Work\CityBlue_Meursault\CityBlue_Meursault_v9_ExactLyrics_Final.mp4",                     145.885, 145.885, 150.385),
]

def upscale_if_needed(rgb):
    h, w = rgb.shape[:2]
    if (w, h) == (W, H):
        return rgb
    up = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_LANCZOS4)
    # Gentle unsharp mask for 480p -> 720p crispness without ringing
    blur = cv2.GaussianBlur(up, (0, 0), 1.0)
    sharp = cv2.addWeighted(up, 1.22, blur, -0.22, 0)
    return np.clip(sharp, 0, 255).astype(np.uint8)

def load_clip(path_str):
    cap = cv2.VideoCapture(path_str)
    assert cap.isOpened(), f"Cannot open {path_str}"
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        frames.append(upscale_if_needed(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
    cap.release()
    return frames, fps

def zoom_frame(rgb, scale):
    if abs(scale - 1.0) < 1e-4:
        return rgb
    M = np.array([
        [scale, 0.0, (1.0 - scale) * W * 0.5],
        [0.0, scale, (1.0 - scale) * H * 0.5],
    ], dtype=np.float32)
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)

def main():
    # 1. Slice exact unbroken master audio from City Blue .mp4
    sp.run([
        FF, "-y", "-v", "error",
        "-ss", f"{T_START:.6f}", "-t", f"{N_TOTAL / FPS:.6f}",
        "-i", str(MASTER_AV),
        "-vn", "-ac", "2", "-ar", "48000", str(TEMP_WAV)
    ], check=True)

    # 2. Load all 10 clips
    loaded = {}
    for label, path_str, nat_t0, s0, s1 in SEGMENTS:
        frs, fps = load_clip(path_str)
        loaded[label] = (frs, fps, nat_t0, s0, s1)
        print(f"Loaded {label:18s}: {len(frs):3d}f @ {fps:5.2f}fps -> timeline [{s0:7.3f}s, {s1:7.3f}s)")

    # 3. Stream-encode 1236 frames directly to FFmpeg (low RAM footprint, crisp CRF 16)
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

    # Pick representative QC frames (mid-point of each of the 10 segments + 2 seams)
    qc_targets = []
    for label, _, _, s0, s1 in SEGMENTS:
        tm = 0.5 * (s0 + s1)
        qc_targets.append((int(round((tm - T_START) * FPS)), f"{label} ({int(tm//60)}:{tm%60:05.2f})"))
    # Add exact Gregor->Rodion hard-cut seam frames (last frame of Gregor & first frame of Rodion)
    qc_targets.append((int(round((109.458 - T_START) * FPS)), "HardCut BEFORE (Gregor end)"))
    qc_targets.append((int(round((109.500 - T_START) * FPS)), "HardCut AFTER (Rodion F0)"))
    qc_map = {fi: lbl for fi, lbl in qc_targets}
    qc_imgs = {}

    for fi in range(N_TOTAL):
        t = T_START + fi / FPS
        # Find active segment
        seg = SEGMENTS[-1]
        for s in SEGMENTS:
            if t < s[4] or s is SEGMENTS[-1]:
                seg = s
                break
        label, _, nat_t0, s0, s1 = seg
        frs, sfps, _, _, _ = loaded[label]
        local_t = max(0.0, t - nat_t0)
        src_idx = int(round(local_t * sfps))
        if src_idx < len(frs):
            frame = frs[src_idx]
        else:
            # Pure static hold (ZERO zoom, ZERO crossfade!) -> razor-sharp HARD CUT to next clip
            frame = frs[-1]

        if fi in qc_map:
            qc_imgs[fi] = (frame.copy(), qc_map[fi])
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    assert rc == 0, f"FFmpeg failed ({rc}):\n{err}"

    print(f"SUCCESS -> {OUT_MP4} ({OUT_MP4.stat().st_size/1024/1024:.2f} MB, {N_TOTAL}f, {N_TOTAL/FPS:.3f}s)")

    # Build 4x3 QC sheet
    tw, th, pad = 420, 236, 22
    sheet = Image.new("RGB", (tw * 4, (th + pad) * 3), (12, 12, 16))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.load_default()
    for idx, (qf, _) in enumerate(qc_targets[:12]):
        r, c = divmod(idx, 4)
        x0, y0 = c * tw, r * (th + pad)
        if qf in qc_imgs:
            img_arr, lbl = qc_imgs[qf]
            sd.text((x0 + 6, y0 + 4), f"F{qf:04d} | {lbl}", fill=(255, 240, 190), font=lf)
            sheet.paste(Image.fromarray(img_arr).resize((tw, th), Image.Resampling.LANCZOS), (x0, y0 + pad))
    sheet.save(OUT_QC, quality=90)
    print(f"Saved QC -> {OUT_QC}")

if __name__ == "__main__":
    main()

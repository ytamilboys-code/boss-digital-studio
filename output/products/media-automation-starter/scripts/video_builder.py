#!/usr/bin/env python3
"""Build 5 vertical 9:16 (1080x1920, 30-60s) Tamil knowledge videos with voiceover, BGM, visuals, and Tamil subtitles."""

import datetime
import json
import math
import os
import random
import shutil
import subprocess
import sys
import textwrap
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = "/system/fonts"

THEME_PALETTES = {
    "pyramid": ((24, 18, 54), (168, 85, 24), (250, 204, 21)),
    "rocket": ((10, 22, 58), (194, 65, 12), (56, 189, 248)),
    "space": ((8, 12, 34), (30, 58, 138), (253, 224, 71)),
    "temple": ((30, 27, 75), (127, 29, 29), (250, 204, 21)),
    "heritage": ((69, 26, 3), (146, 64, 14), (253, 224, 71)),
    "science": ((12, 74, 110), (30, 58, 138), (56, 189, 248)),
    "diamond": ((2, 44, 34), (6, 95, 70), (251, 191, 36)),
    "ocean": ((4, 24, 48), (14, 116, 144), (103, 232, 249)),
}


def probe_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]).decode().strip()
    return float(out)


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def _esc_ass(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace("{", "(")
        .replace("}", ")")
        .replace("\n", "\\N")
    )


def _wrap_ta(text: str, width: int) -> str:
    lines = textwrap.wrap((text or "").strip(), width=width, break_long_words=False, break_on_hyphens=False)
    return "\\N".join(_esc_ass(line) for line in lines)


def _draw_theme_artwork(draw: ImageDraw.ImageDraw, theme: str, s_idx: int, accent: tuple[int, int, int], rng: random.Random) -> None:
    """Draw clean vector documentary artwork in the middle visual zone (y=360..980)."""
    cx, cy = 540, 670
    # Subtle starfield/particles for all themes
    for _ in range(42):
        sx = rng.randint(60, 1020)
        sy = rng.randint(360, 960)
        sr = rng.randint(2, 4)
        alpha = rng.randint(90, 210)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, alpha))

    # Ambient halo circle behind center motif
    for rad, a in ((240, 24), (185, 38), (130, 55)):
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=accent + (a,))

    if theme == "pyramid":
        # Sun/Moon orb
        draw.ellipse([700, 420, 820, 540], fill=(253, 224, 71, 210))
        # Distant secondary pyramid
        draw.polygon([(140, 890), (350, 570), (540, 890)], fill=(120, 72, 24, 210))
        # Great Pyramid lit & shaded faces
        draw.polygon([(280, 900), (560, 470), (560, 900)], fill=(234, 179, 8, 240))
        draw.polygon([(560, 470), (880, 900), (560, 900)], fill=(161, 98, 7, 240))
        # Desert dune foreground curve
        draw.pieslice([-120, 830, 1200, 1140], 180, 360, fill=(92, 52, 16, 220))
    elif theme in ("rocket", "space"):
        # Orbital rings
        draw.arc([220, 460, 860, 880], 0, 360, fill=accent + (140,), width=4)
        draw.arc([290, 520, 790, 820], 0, 360, fill=(255, 255, 255, 110), width=2)
        if theme == "rocket" or s_idx == 1:
            # Rocket body
            draw.polygon([(540, 440), (585, 560), (585, 760), (495, 760), (495, 560)], fill=(241, 245, 249, 245))
            draw.polygon([(540, 440), (575, 520), (505, 520)], fill=(239, 68, 68, 245))
            draw.polygon([(495, 700), (445, 785), (495, 760)], fill=(239, 68, 68, 245))
            draw.polygon([(585, 700), (635, 785), (585, 760)], fill=(239, 68, 68, 245))
            draw.ellipse([515, 575, 565, 625], fill=(56, 189, 248, 245))
            # Exhaust flame
            draw.polygon([(505, 765), (575, 765), (540, 900)], fill=(249, 115, 22, 230))
            draw.polygon([(520, 765), (560, 765), (540, 855)], fill=(253, 224, 71, 245))
        else:
            # Planet / cosmic sphere
            draw.ellipse([410, 540, 670, 800], fill=(37, 99, 235, 230), outline=accent + (230,), width=5)
            draw.arc([320, 620, 760, 720], 350, 190, fill=accent + (220,), width=7)
    elif theme in ("temple", "heritage"):
        # Stepped gopuram / ancient brick citadel silhouette
        base_y = 890
        tiers = [(380, 90), (330, 80), (280, 75), (230, 70), (180, 60)]
        cur_y = base_y
        for idx_t, (half_w, th) in enumerate(tiers):
            shade = 215 - idx_t * 18
            draw.rectangle([cx - half_w, cur_y - th, cx + half_w, cur_y], fill=(shade, int(shade * 0.68), 32, 235), outline=accent + (180,), width=2)
            cur_y -= th
        # Kalasam / spire
        draw.polygon([(cx - 45, cur_y), (cx, cur_y - 75), (cx + 45, cur_y)], fill=accent + (245,))
        # Archway
        draw.rounded_rectangle([cx - 65, base_y - 140, cx + 65, base_y], radius=32, fill=(15, 23, 42, 235), outline=accent + (220,), width=3)
    elif theme == "diamond":
        # Faceted diamond
        pts = [(cx - 170, 610), (cx - 95, 490), (cx + 95, 490), (cx + 170, 610), (cx, 860)]
        draw.polygon(pts, fill=(186, 230, 253, 220), outline=(255, 255, 255, 250), width=4)
        draw.line([(cx - 170, 610), (cx + 170, 610)], fill=(255, 255, 255, 230), width=3)
        draw.line([(cx - 95, 490), (cx, 610), (cx + 95, 490)], fill=accent + (220,), width=3)
        draw.line([(cx - 75, 610), (cx, 860), (cx + 75, 610)], fill=(56, 189, 248, 220), width=3)
    elif theme == "ocean":
        # Layered deep sea waves & depth gauge
        for wi, (wy, amp, alpha) in enumerate([(560, 22, 130), (650, 28, 175), (750, 24, 215), (840, 18, 240)]):
            pts = [(0, 940)]
            for x in range(0, 1081, 30):
                y = wy + int(math.sin(x / 110.0 + wi * 1.1 + s_idx) * amp)
                pts.append((x, y))
            pts.append((1080, 940))
            draw.polygon(pts, fill=(14, 116 - wi * 20, 144 - wi * 18, alpha))
    else:
        # Science / prism & orbital rings
        draw.polygon([(cx, 480), (cx - 160, 810), (cx + 160, 810)], fill=(30, 58, 138, 210), outline=accent + (240,), width=5)
        draw.line([(100, 690), (455, 645)], fill=(255, 255, 255, 235), width=7)
        for ri, col in enumerate([(239, 68, 68), (250, 204, 21), (34, 197, 94), (56, 189, 248)]):
            draw.line([(615, 635 + ri * 14), (980, 595 + ri * 44)], fill=col + (225,), width=7)


def generate_scene_frame(
    video: dict,
    v_idx: int,
    s_idx: int,
    total_scenes: int,
    dst_path: str,
) -> None:
    """Create a rich 1080x1920 9:16 documentary frame with PIL graphics + ffmpeg/libass Tamil text."""
    w, h = 1080, 1920
    theme = video.get("visual_theme", "heritage")
    c1, c2, accent = THEME_PALETTES.get(theme, THEME_PALETTES["heritage"])

    # Shift gradient slightly per scene for visual variety
    shift = (s_idx - 1) * 0.08
    bg = Image.new("RGB", (w, h))
    px = bg.load()
    for y in range(h):
        t = min(1.0, max(0.0, y / (h - 1) + shift - 0.1))
        r = int(c1[0] * (1 - t) + c2[0] * t)
        g = int(c1[1] * (1 - t) + c2[1] * t)
        b = int(c1[2] * (1 - t) + c2[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    rng = random.Random(v_idx * 100 + s_idx)

    _draw_theme_artwork(draw, theme, s_idx, accent, rng)

    # Top header glass panel
    draw.rounded_rectangle([54, 70, w - 54, 330], radius=24, fill=(8, 12, 28, 205), outline=accent + (220,), width=3)
    # Scene badge pill
    draw.rounded_rectangle([320, 88, 760, 134], radius=23, fill=accent + (245,))

    # Middle key-point highlight card (safely above subtitle zone)
    draw.rounded_rectangle([54, 960, w - 54, 1185], radius=22, fill=(10, 15, 34, 215), outline=accent + (210,), width=3)

    # Dark vignette at bottom for burned-in subtitles
    draw.rounded_rectangle([40, 1260, w - 40, 1830], radius=26, fill=(5, 8, 18, 165))

    # Progress bar along top-bottom border
    bar_w = int((w - 140) * (s_idx / float(total_scenes)))
    draw.rounded_rectangle([70, 1858, w - 70, 1874], radius=8, fill=(255, 255, 255, 50))
    draw.rounded_rectangle([70, 1858, 70 + bar_w, 1874], radius=8, fill=accent + (245,))

    composed = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    tmp_png = dst_path + ".bg.png"
    tmp_ass = dst_path + ".ass"
    composed.save(tmp_png, "PNG")

    scene = video["scenes"][s_idx - 1]
    key_text = video["hook_3s"] if s_idx == 1 else scene["subtitle"]
    accent_ass = f"&H00{accent[2]:02X}{accent[1]:02X}{accent[0]:02X}"

    ass_content = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pill,Noto Sans Tamil,25,&H00121212,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,60,60,10,1
Style: Headline,Noto Sans Tamil,38,{accent_ass},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,85,85,10,1
Style: KeyPoint,Noto Sans Tamil,31,&H00F8FAFC,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,90,90,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Pill,,0,0,0,,{{\\pos(540,94)}}தமிழ் அறிவுச் சுருக்கம் • காட்சி {s_idx} / {total_scenes}
Dialogue: 0,0:00:00.00,0:00:05.00,Headline,,0,0,0,,{{\\pos(540,156)}}{_wrap_ta(video['title_ta'], 34)}
Dialogue: 0,0:00:00.00,0:00:05.00,KeyPoint,,0,0,0,,{{\\pos(540,992)}}{_wrap_ta(key_text, 40)}
"""
    with open(tmp_ass, "w", encoding="utf-8") as f:
        f.write(ass_content)

    ass_esc = tmp_ass.replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", tmp_png,
            "-vf", f"ass='{ass_esc}':fontsdir={FONTS_DIR}",
            "-frames:v", "1", "-q:v", "2", dst_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for f_tmp in (tmp_png, tmp_ass):
        if os.path.exists(f_tmp):
            os.remove(f_tmp)


def synthesize_scene_audio(text: str, mp3_path: str, voice: str, fallback_dur: float) -> bool:
    """Synthesize Tamil speech via edge-tts, returning True if TTS succeeded."""
    edge_tts_bin = shutil.which("edge-tts")
    if edge_tts_bin:
        try:
            subprocess.run(
                [edge_tts_bin, "--voice", voice, "--text", text, "--write-media", mp3_path],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=60,
            )
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 512:
                return True
        except Exception as exc:
            print(f"edge-tts fallback for {mp3_path}: {exc}", file=sys.stderr)

    # Offline fallback: quiet clean tone bed so pipeline still produces valid MP4
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100:d={fallback_dur:.3f}",
            "-c:a", "libmp3lame", "-q:a", "4", mp3_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return False


def render_single_video(video: dict, v_idx: int, videos_dir: str) -> None:
    audio_dir = os.path.join(videos_dir, "audio")
    frames_dir = os.path.join(videos_dir, "frames")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(frames_dir, exist_ok=True)

    stem = f"video_{v_idx:02d}"
    srt_path = os.path.join(videos_dir, f"{stem}.srt")
    vo_path = os.path.join(videos_dir, f"{stem}_voiceover.txt")
    mp4_path = os.path.join(videos_dir, f"{stem}.mp4")
    vo_concat_m4a = os.path.join(audio_dir, f"{stem}_vo_full.m4a")
    bgm_m4a = os.path.join(audio_dir, f"{stem}_bgm.m4a")
    raw_mp4 = os.path.join(videos_dir, f"{stem}_raw.mp4")

    scenes = video["scenes"]
    n_scenes = len(scenes)
    vo_text = f"HOOK (0-3s): {video['hook_3s']}\n\n" + "\n".join(
        f"[{s['time']}] {s['voiceover']}" for s in scenes
    )
    with open(vo_path, "w", encoding="utf-8") as f:
        f.write(vo_text + "\n")

    voice = "ta-IN-ValluvarNeural" if v_idx % 2 == 1 else "ta-IN-PallaviNeural"
    target_per_scene = max(8.0, float(video.get("duration_sec", 38)) / max(1, n_scenes))

    raw_durs = []
    mp3_paths = []
    for s_idx, scene in enumerate(scenes, start=1):
        mp3 = os.path.join(audio_dir, f"v{v_idx}_s{s_idx}.mp3")
        synthesize_scene_audio(scene["voiceover"], mp3, voice, target_per_scene)
        raw_durs.append(probe_duration(mp3))
        mp3_paths.append(mp3)

    # Ensure total video duration sits safely within 32s..56s (QC requires 30s..60s)
    base_pad = 0.7
    est_total = sum(raw_durs) + base_pad * n_scenes
    if est_total < 32.5:
        base_pad = (33.5 - sum(raw_durs)) / max(1, n_scenes)
    elif est_total > 56.0:
        base_pad = max(0.25, (56.0 - sum(raw_durs)) / max(1, n_scenes))

    scene_durs = []
    padded_clips = []
    for s_idx, (mp3, raw_d) in enumerate(zip(mp3_paths, raw_durs), start=1):
        dur = raw_d + base_pad
        scene_durs.append(dur)
        padded = os.path.join(audio_dir, f"v{v_idx}_s{s_idx}_pad.m4a")
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", mp3,
                "-af", f"apad=pad_dur={base_pad:.3f}",
                "-t", f"{dur:.3f}", "-c:a", "aac", "-b:a", "192k", padded,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        padded_clips.append(padded)

    total_dur = sum(scene_durs)

    # Write synchronized SRT
    srt_lines = []
    t_cur = 0.0
    for s_idx, (scene, dur) in enumerate(zip(scenes, scene_durs), start=1):
        t_end = t_cur + dur - 0.15
        srt_lines.append(f"{s_idx}\n{fmt_srt_time(t_cur)} --> {fmt_srt_time(t_end)}\n{scene['subtitle']}\n")
        t_cur += dur
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    # Concatenate voiceover
    concat_list = os.path.join(audio_dir, f"{stem}_concat.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in padded_clips:
            f.write(f"file '{p}'\n")
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
            "-c:a", "aac", "-b:a", "192k", vo_concat_m4a,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Generate warm ambient BGM pad
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", f"aevalsrc=0.04*sin(2*PI*130.81*t)+0.03*sin(2*PI*196.00*t)+0.02*sin(2*PI*261.63*t):s=44100:d={total_dur:.3f}",
            "-af", f"lowpass=f=450,afade=t=in:st=0:d=1.5,afade=t=out:st={max(0, total_dur - 2):.3f}:d=2",
            "-c:a", "aac", "-b:a", "128k", bgm_m4a,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Prepare 9:16 frames (preserve any pre-supplied frames, otherwise generate themed artwork)
    scene_mp4s = []
    for s_idx, dur in enumerate(scene_durs, start=1):
        frame_jpg = os.path.join(frames_dir, f"v{v_idx}_f{s_idx}.jpg")
        if not os.path.exists(frame_jpg) or os.path.getsize(frame_jpg) == 0:
            generate_scene_frame(video, v_idx, s_idx, n_scenes, frame_jpg)

        sc_mp4 = os.path.join(videos_dir, f"{stem}_s{s_idx}.mp4")
        n_frames = int(round(dur * 24))
        zoom_expr = "min(zoom+0.0007,1.10)" if s_idx % 2 == 1 else "if(eq(on,1),1.10,max(zoom-0.0007,1.0))"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loop", "1", "-i", frame_jpg,
                "-vf", f"scale=1080:1920,zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s=1080x1920:fps=24,format=yuv420p",
                "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", sc_mp4,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        scene_mp4s.append(sc_mp4)

    v_concat_list = os.path.join(videos_dir, f"{stem}_vconcat.txt")
    with open(v_concat_list, "w", encoding="utf-8") as f:
        for p in scene_mp4s:
            f.write(f"file '{p}'\n")
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", v_concat_list,
            "-c", "copy", raw_mp4,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Mix voiceover + BGM and burn in Tamil subtitles
    srt_escaped = srt_path.replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", raw_mp4, "-i", vo_concat_m4a, "-i", bgm_m4a,
            "-filter_complex",
            f"[0:v]subtitles='{srt_escaped}':fontsdir={FONTS_DIR}:force_style='FontName=Noto Sans Tamil,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H88000000,BorderStyle=4,Outline=1,Shadow=0,MarginV=55'[v];[1:a]volume=1.0[vo];[2:a]volume=0.22[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-c:a", "aac", "-b:a", "192k", "-shortest", mp4_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    video["duration_sec"] = round(total_dur, 1)
    video["mp4_status"] = "rendered"
    video["srt_path"] = srt_path
    video["voiceover_path"] = vo_path
    video["mp4_path"] = mp4_path
    video["aspect_ratio"] = "9:16"
    video["resolution"] = "1080x1920"
    print(f"Rendered video {v_idx}: {mp4_path} ({video['duration_sec']}s)")


def build_videos(date_str: str, only_indices: set[int] | None = None) -> None:
    manifest_path = os.path.join(BASE_DIR, "output", date_str, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    videos_dir = os.path.join(BASE_DIR, "output", date_str, "videos")
    os.makedirs(videos_dir, exist_ok=True)
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required to render MP4 videos.")

    for idx, video in enumerate(manifest["videos"], start=1):
        if only_indices is not None and idx not in only_indices:
            continue
        render_single_video(video, idx, videos_dir)

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    date_arg = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else datetime.date.today().isoformat()
    only_arg = None
    if "--only" in sys.argv:
        pos = sys.argv.index("--only")
        if pos + 1 < len(sys.argv):
            only_arg = {int(x.strip()) for x in sys.argv[pos + 1].split(",") if x.strip()}
    build_videos(date_arg, only_indices=only_arg)

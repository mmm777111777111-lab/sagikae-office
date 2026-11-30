#!/usr/bin/env python3
"""고정 엔딩 CTA 템플릿 (시간도둑 POV 쇼츠 공용).

"다음 썰은 더 미쳤습니다" → 구독하기 탭(구독중 ✓ + 알림 설정 완료) → 좋아요 탭(+1)
→ "여러분이라면 손절 vs 복수? 댓글로 알려주세요!" → "다음 실화 놓치지 마세요" + 빨간 테두리 깜빡임.
길이 5.93초(178프레임), 1080x1920, 30fps.

사용법:
  python3 cta_ending.py --bg 마지막장면.mp4 --out cta.mp4          # 배경 영상(마지막 장면 이어서)을 흐리게+어둡게 깔고 렌더
  python3 cta_ending.py --out cta_alpha.mov --alpha                # 투명 배경 오버레이(프리미어/파이널컷/다빈치용)
  python3 cta_ending.py --bg bg.mp4 --out cta.mp4 --comment "여러분이라면\n{r:손절} vs {y:용서}?"
본편에 붙일 땐 본편 끝 직후(=CTA 0초)에 이어 붙이면 됩니다. 효과음 타이밍은 README.md 참고.
"""
import argparse, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
DUR = 5.933
FONT900 = os.path.join(HERE, "fonts", "NotoSansKR-Black.ttf")
FONT700 = os.path.join(HERE, "fonts", "NotoSansKR-Bold.ttf")
YEL = (255, 212, 0)
RED = (255, 59, 48)
WHITE = (255, 255, 255)

ap = argparse.ArgumentParser()
ap.add_argument("--bg", help="배경 영상 또는 이미지 (없으면 검정)")
ap.add_argument("--bg-start", type=float, default=0.0, help="배경 영상 시작 초")
ap.add_argument("--out", required=True)
ap.add_argument("--alpha", action="store_true", help="투명 배경 .mov (ProRes 4444)로 출력")
ap.add_argument("--tag", default="시간도둑 POV · 매주 실화 업로드")
ap.add_argument("--hook1", default="다음 썰은")
ap.add_argument("--hook2", default="{y:더 미쳤습니다}")
ap.add_argument("--comment", default="여러분이라면\n{r:손절} vs {y:복수}?")
ap.add_argument("--comment2", default="{y:댓글로 알려주세요!}")
ap.add_argument("--last", default="{r:다음 실화} 놓치지 마세요")
ARGS = ap.parse_args()
ARGS.comment = ARGS.comment.replace("\\n", "\n")

def F(sz, w=900):
    return ImageFont.truetype(FONT900 if w == 900 else FONT700, sz)

# ---------------------------------------------------------------- text helpers
def parse(line):
    runs = []
    for m in re.finditer(r"\{([yr]):([^}]*)\}|([^{]+)", line):
        if m.group(3):
            runs.append((m.group(3), WHITE))
        else:
            runs.append((m.group(2), YEL if m.group(1) == "y" else RED))
    return runs

def text_block(markup, size, stroke=9, gap=1.18, shadow=True, fill_override=None):
    font = F(size)
    lines = [parse(l) for l in markup.split("\n")]
    widths = [sum(font.getlength(t) for t, _ in l) for l in lines]
    lh = int(size * gap)
    pad = stroke + 24
    w = int(max(widths)) + pad * 2
    h = lh * len(lines) + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (runs, lw) in enumerate(zip(lines, widths)):
        x = (w - lw) / 2
        y = pad + i * lh
        for t, c in runs:
            d.text((x, y), t, font=font, fill=fill_override or c, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += font.getlength(t)
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 170), (0, 0), img.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        base = Image.new("RGBA", img.size, (0, 0, 0, 0))
        base.alpha_composite(sh, (0, 8))
        base.alpha_composite(img)
        img = base
    return img


def ease_out_back(x):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def paste_scaled(canvas, img, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    im = img
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------------------------------------------------------------- CTA assets
def pill_button(w, h, fill, label, icon, label_col=WHITE, outline=None):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill, outline=outline, width=6 if outline else 0)
    f = F(int(h * 0.46))
    tw = f.getlength(label)
    icon_w = int(h * 0.5)
    total = icon_w + 26 + tw
    x0 = (w - total) / 2
    icon(d, x0, h / 2, icon_w)
    d.text((x0 + icon_w + 26, h / 2 + 2), label, font=f, fill=label_col, anchor="lm")
    return img

def bell(d, x, cy, s, col=WHITE):
    d.pieslice((x + s * 0.12, cy - s * 0.48, x + s * 0.88, cy + s * 0.28), 180, 360, fill=col)
    d.polygon([(x + s * 0.12, cy - s * 0.1), (x + s * 0.88, cy - s * 0.1), (x + s, cy + s * 0.28), (x, cy + s * 0.28)], fill=col)
    d.ellipse((x + s * 0.38, cy + s * 0.26, x + s * 0.62, cy + s * 0.48), fill=col)

def check(d, x, cy, s, col=WHITE):
    d.line([(x + s * 0.05, cy), (x + s * 0.38, cy + s * 0.32), (x + s * 0.95, cy - s * 0.38)], fill=col, width=int(s * 0.16), joint="curve")

def heart(d, x, cy, s, col=RED):
    r = s * 0.27
    d.ellipse((x + s * 0.02, cy - s * 0.42, x + s * 0.02 + 2 * r, cy - s * 0.42 + 2 * r), fill=col)
    d.ellipse((x + s * 0.98 - 2 * r, cy - s * 0.42, x + s * 0.98, cy - s * 0.42 + 2 * r), fill=col)
    d.polygon([(x + s * 0.04, cy - s * 0.1), (x + s * 0.96, cy - s * 0.1), (x + s * 0.5, cy + s * 0.45)], fill=col)

SUB_ON = pill_button(820, 190, (255, 0, 51), "구독하기", bell)
SUB_DONE = pill_button(820, 190, (58, 58, 62), "구독중", check, outline=(255, 255, 255))
LIKE_ON = pill_button(820, 170, (255, 212, 0), "좋아요", lambda d, x, cy, s: heart(d, x, cy, s, (40, 40, 40)), label_col=(20, 20, 20))
LIKE_DONE = pill_button(820, 170, (255, 212, 0), "좋아요 +1", lambda d, x, cy, s: heart(d, x, cy, s, RED), label_col=(20, 20, 20), outline=(255, 59, 48))
HOOK1 = text_block(ARGS.hook1, 100, stroke=10)
HOOK2 = text_block(ARGS.hook2, 138, stroke=12)
TAG = None
def tag_img():
    f = F(40, 700)
    t = ARGS.tag
    w = int(f.getlength(t)) + 70
    img = Image.new("RGBA", (w, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, w - 3, 81), radius=40, fill=(0, 0, 0, 170), outline=(232, 185, 49), width=3)
    d.text((w / 2, 42), t, font=f, fill=WHITE, anchor="mm")
    return img
TAG = tag_img()
CMT = text_block(ARGS.comment, 84, stroke=9)
CMT2 = text_block(ARGS.comment2, 62, stroke=7)
BELL_TXT = text_block("{y:알림 설정 완료!}", 50, stroke=6)
PLUS = text_block("{r:+1}", 90, stroke=8)
LAST = text_block(ARGS.last, 70, stroke=8)

def finger(canvas, x, y, press):
    d = ImageDraw.Draw(canvas)
    r = 46 if not press else 38
    d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=(0, 0, 0, 90))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235), outline=(30, 30, 30, 255), width=5)

def ripple(canvas, x, y, k):
    if not (0 <= k <= 1):
        return
    d = ImageDraw.Draw(canvas)
    r = 40 + 200 * k
    a = int(255 * (1 - k))
    d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, a), width=10)

def lerp(a, b, k):
    return a + (b - a) * k

def smooth(k):
    k = min(1, max(0, k)); return k * k * (3 - 2 * k)

def draw_cta(canvas, tr):
    # hook headline
    k = min(1, tr / 0.28)
    sc = lerp(1.9, 1.0, smooth(k))
    shake = 0 if tr > 0.55 else 16 * (1 - tr / 0.55) * math.sin(tr * 90)
    paste_scaled(canvas, TAG, 540, 300, 1.0, min(1, tr / 0.2))
    paste_scaled(canvas, HOOK1, 540 + shake, 470, sc, min(1, tr / 0.12))
    paste_scaled(canvas, HOOK2, 540 - shake, 615, (sc * (1 + 0.03 * math.sin(tr * 8)) if tr > 0.6 else sc), min(1, tr / 0.12))
    # subscribe button
    SY, LY = 900, 1170
    t_sub, t_tap = 0.45, 1.45
    if tr >= t_sub:
        k = min(1, (tr - t_sub) / 0.3)
        sc = ease_out_back(k)
        if tr < t_tap:
            sc *= 1 + 0.045 * math.sin((tr - t_sub) * 14)
            img = SUB_ON
        else:
            pk = (tr - t_tap)
            sc *= 1 + 0.12 * math.exp(-pk * 9) * math.cos(pk * 30)
            img = SUB_DONE
        paste_scaled(canvas, img, 540, SY, sc)
        if t_tap <= tr < 1.95:
            paste_scaled(canvas, BELL_TXT, 540, SY + 140, 1.0, min(1, (tr - t_tap - 0.15) / 0.12) if tr > t_tap + 0.15 else 0)
    # like button
    t_like, t_ltap = 1.9, 2.35
    if tr >= t_like:
        k = min(1, (tr - t_like) / 0.3)
        sc = ease_out_back(k)
        if tr < t_ltap:
            sc *= 1 + 0.045 * math.sin((tr - t_like) * 14)
            img = LIKE_ON
        else:
            pk = tr - t_ltap
            sc *= 1 + 0.14 * math.exp(-pk * 9) * math.cos(pk * 30)
            img = LIKE_DONE
        paste_scaled(canvas, img, 540, LY + (0 if tr < t_tap + 1.1 else 0), sc)
        if t_ltap <= tr < t_ltap + 0.9:
            pk = (tr - t_ltap) / 0.9
            paste_scaled(canvas, PLUS, 860, LY - 40 - 160 * pk, 1.0, 1 - pk)
    # finger cursor path
    def cur():
        # (time, x, y)
        keys = [(0.95, 900, 1700), (1.40, 700, SY + 20), (1.65, 700, SY + 20), (2.25, 700, LY + 20), (2.6, 700, LY + 20), (2.9, 1000, 1900)]
        if tr < keys[0][0] or tr > keys[-1][0]:
            return None
        for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
            if t0 <= tr <= t1:
                k = smooth((tr - t0) / (t1 - t0))
                return lerp(x0, x1, k), lerp(y0, y1, k)
    c = cur()
    ripple(canvas, 700, SY + 20, (tr - t_tap) / 0.45)
    ripple(canvas, 700, LY + 20, (tr - t_ltap) / 0.45)
    if c:
        press = (t_tap - 0.05 <= tr <= t_tap + 0.12) or (t_ltap - 0.05 <= tr <= t_ltap + 0.12)
        finger(canvas, c[0], c[1], press)
    # comment hook
    t_c = 2.85
    if tr >= t_c:
        k = smooth((tr - t_c) / 0.3)
        paste_scaled(canvas, CMT, 540, lerp(1900, 1420, k), 1.0)
        if tr >= t_c + 0.45:
            k2 = min(1, (tr - t_c - 0.45) / 0.25)
            paste_scaled(canvas, CMT2, 540, 1590, ease_out_back(k2) * (1 + 0.04 * math.sin(tr * 10)))
    # final flashing line + frame border
    t_l = 4.2
    if tr >= t_l:
        on = (int((tr - t_l) * 4) % 2 == 0)
        paste_scaled(canvas, LAST, 540, 1760, 1.0 + (0.05 if on else 0))
        if on:
            d = ImageDraw.Draw(canvas)
            d.rectangle((6, 6, W - 7, H - 7), outline=(255, 0, 51, 255), width=14)



def bg_frames(n):
    if not ARGS.bg:
        while True:
            yield Image.new("RGB", (W, H), (0, 0, 0))
    vf = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"tpad=stop_mode=clone:stop_duration=10")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ARGS.bg_start), "-i", ARGS.bg, "-vf", vf,
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    if ARGS.bg.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        cmd[3:3] = ["-loop", "1"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    last = Image.new("RGB", (W, H))
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), b)
        yield last

def main():
    n = int(round(DUR * FPS))
    if ARGS.alpha:
        enc_args = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
        pix = "rgba"
    else:
        enc_args = ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p"]
        pix = "rgb24"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", *enc_args, ARGS.out], stdin=subprocess.PIPE)
    bgs = bg_frames(n)
    for i in range(n):
        tr = i / FPS
        if ARGS.alpha:
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        else:
            img = next(bgs).filter(ImageFilter.GaussianBlur(14))
            img = Image.fromarray((np.asarray(img).astype(np.float32) * 0.32).astype(np.uint8))
            canvas = img.convert("RGBA")
        draw_cta(canvas, tr)
        if tr < 0.15 and not ARGS.alpha:  # 시작 플래시
            canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - tr / 0.15)))))
        enc.stdin.write(canvas.tobytes() if ARGS.alpha else canvas.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait()
    print("ok", ARGS.out)

if __name__ == "__main__":
    main()

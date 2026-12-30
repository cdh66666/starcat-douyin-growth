"""Typography and geometry-linked annotations for the river trial."""

import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from lines import segments
from PIL import Image, ImageDraw, ImageFont

base = Path("build/reach")
out = Path("review/EXP01_百米机械臂")
out.mkdir(exist_ok=True, parents=True)
white = "#fffefd"
coal = "#0a131d"
orange = "#ffb138"
cyan = "#89efe9"


@lru_cache(None)
def font(s):
    return ImageFont.truetype(
        os.getenv("FONT", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), s, index=2
    )


def fade(stops):
    lum = np.interp(np.arange(1920), [a for a, b in stops], [b for a, b in stops]).astype("uint8")
    layer = Image.new("RGBA", (1080, 1920), coal)
    layer.putalpha(Image.fromarray(lum[:, None]).resize(layer.size))
    return layer


def txt(d, xy, label, s, f=white, stroke=2, anchor="mm", limit=0):
    while limit and font(s).getlength(label) > limit:
        s -= 1
    x, y = xy
    d.text(
        (x, y + 3),
        label,
        font=font(s),
        anchor=anchor,
        fill=coal,
        stroke_width=stroke + 1,
        stroke_fill=coal,
    )
    d.text(xy, label, font=font(s), anchor=anchor, fill=f, stroke_width=stroke, stroke_fill=coal)


def ident(d):
    d.rectangle((68, 114, 75, 184), fill=orange)
    d.text(
        (94, 112),
        "星猫造物局    /    EXP. 01",
        font=font(34),
        anchor="lt",
        fill=white,
        stroke_width=1,
        stroke_fill=coal,
    )
    d.text(
        (95, 159),
        "AI 生成    ·    虚构工程实验",
        font=font(26),
        anchor="lt",
        fill=white,
        stroke_width=1,
        stroke_fill=coal,
    )


def cover():
    bg = Image.open(base / "cover.png").convert("RGBA")
    bg.alpha_composite(fade([(0, 181), (617, 9), (1010, 0), (1590, 203), (1920, 245)]))
    d = ImageDraw.Draw(bg)
    ident(d)
    txt(d, (77, 316), "100 米", 177, orange, 3, "lm")
    txt(d, (77, 515), "机械臂", 170, white, 3, "lm")
    d.line((80, 1350, 232, 1350), fill=orange, width=10)
    txt(d, (77, 1473), "还需要轮子吗？", 121, white, 3, "lm")
    bg.convert("RGB").save(out / "cover.jpg", quality=97, subsampling=0)
    bg.thumbnail((405, 720))
    bg.convert("RGB").save(base / "cover_small.jpg", quality=94)


def project():
    pts = {}
    for row in (base / "points.txt").read_text().splitlines():
        if not row.startswith("@ "):
            continue
        _, i, *z = row.split()
        pts[int(i)] = np.asarray(z, float).reshape(-1, 2)
    assert len(pts) == 1296
    return pts


points = project()


def line(d, a, b, color=orange, width=5):
    xy = [tuple(a), tuple(b)]
    d.line(xy, fill=coal, width=width + 3)
    d.line(xy, fill=color, width=width)


def dashed(d, a, b, color=white):
    left, right = np.array(a), np.array(b)
    diff = right - left
    n = max(1, int(np.linalg.norm(diff) / 26))
    for i in range(n):
        line(d, left + diff * i / n, left + diff * (i + 0.56) / n, color, 3)


def ring(d, point, r=19, col=orange):
    x, y = point
    for w, shade in ((9, coal), (5, col)):
        d.ellipse((x - r, y - r, x + r, y + r), outline=shade, width=w)


def tag(d, x, y, label, shade=white, size=43):
    w = round(font(size).getlength(label) / 2) + 21
    d.rounded_rectangle((x - w, y - size * 0.8, x + w, y + size * 0.92), 6, fill=coal)
    d.text((x, y - 4), label, font=font(size), anchor="mm", fill=shade)


def dims(d, x1, x2, y, name, shade=orange):
    line(d, (x1, y), (x2, y), shade)
    for x in (x1, x2):
        line(d, (x, y - 18), (x, y + 18), shade)
    tag(d, (x1 + x2) / 2, y, name, shade)


def measurement(d, t, P):
    back, end, foot, load, ground, root, pivot, contact, ref, *beam = P
    if 1.71 < t < 3.66:
        if 38 < end[0] < 1030 and 250 < end[1] < 1580:
            ring(d, end, 26)
            line(d, end, end + [0, -143], orange, 3)
            tag(d, min(824, max(195, end[0])), end[1] - 153, "末端夹爪", white, 38)
    if 6.12 <= t < 7.86:
        txt(d, (80, 316), "01   /   1 m", 61, orange, 2, "lm")
    if 8.12 < t < 9.52:
        tag(d, 194, 354, "负载  1 kg", white)
    if 10.75 <= t < 14.50:
        txt(d, (80, 316), "02   /   10 m", 61, orange, 2, "lm")
        if 13.32 <= t < 14.5:
            ring(d, load, 32)
    if 16.97 < t < 18.84:
        x = back[0] + 110
        y1, y2 = back[1], ground[1]
        line(d, (x, y1), (x, y2), orange, 6)
        for y in (y1, y2):
            line(d, (x - 22, y), (x + 22, y), orange, 5)
        tag(d, x + 127, (y1 + y2) / 2, "离地", orange, 45)
    if 20.67 <= t < 22.22:
        ring(d, foot, 35)
        line(d, foot, foot + [117, -198])
        tag(d, foot[0] + 117, foot[1] - 198, "支点", orange)
    if 22.22 <= t < 27.98:
        q = t < 23.68
        y = 1164 if not q else 1287
        for pt in (pivot, contact):
            dashed(d, pt, (pt[0], y), white)
            ring(d, pt, 14)
        dashed(d, load, contact)
        dims(d, pivot[0], contact[0], y, "1 m" if q else "10 m")
        txt(d, (78, 307), "箱子的重力矩  =  重力 × 水平距离", 43, white, 2, "lm")
        txt(d, (78, 417), "9.8 N·m" if q else "98 N·m", 82, orange, 3, "lm")
        txt(d, (78, 517), "只计箱子    1 kg  ×  9.8 m/s²", 33, white, 1, "lm")
    if 29.96 <= t < 30.62:
        tag(d, 280, 368, "支脚已锁定", cyan)
    if 30.62 <= t < 35.27:
        txt(d, (80, 316), "03   /   100 m", 63, orange, 2, "lm")
        if t > 32.91:
            line(d, root, ref, orange, 6)
            for pt in (root, ref):
                ring(d, pt, 20)
            tag(d, (root[0] + ref[0]) / 2, (root[1] + ref[1]) / 2, "100 m")
    if 35.27 <= t < 37.4 and 113 < load[0] < 963:
        ring(d, load, 28, cyan)
    if 39.75 <= t < 41.39:
        for pt, label, shade in ((load, "目标", white), (end, "夹爪", orange)):
            ring(d, pt, 21, shade)
            line(d, pt, (pt[0] - 194, pt[1]), shade)
            tag(d, pt[0] - 237, pt[1], label, shade)
    if 41.39 <= t < 44.81:
        dashed(d, root, ref, white)
        for a, b in zip(beam, beam[1:]):
            line(d, a, b, orange, 8)
        ring(d, end, 15)
        line(d, ref, end, cyan, 4)
        tag(d, 589, 738, "水平基准", white, 37)
        line(
            d,
            (589, 774),
            (601, root[1] + (ref[1] - root[1]) * (601 - root[0]) / (ref[0] - root[0])),
            white,
            3,
        )
        tag(d, 482, 1184, "自重下挠 · 幅度示意", orange, 39)
        line(d, (485, 1149), beam[23], orange, 3)
    if 44.81 <= t < 47.73:
        u = min(1, (t - 44.81) / 2.88)
        txt(d, (80, 321), "桥面行驶   /   时间压缩", 41, white, 2, "lm")
        txt(d, (80, 423), f"{99 * u * u * (3 - 2 * u):04.1f} m", 86, orange, 3, "lm")
    if 47.73 <= t < 49.83:
        txt(d, (79, 320), "行驶 99 m   +   伸臂 1 m", 53, orange, 2, "lm")
    if 51.68 <= t:
        txt(d, (79, 320), "100 m    /    取回成功", 50, orange, 2, "lm")


def baseimage():
    img = fade([(0, 169), (450, 0), (1140, 0), (1540, 157), (1920, 195)])
    ident(ImageDraw.Draw(img))
    return img


sheet = baseimage()


def title(i):
    t = i / 24
    im = sheet.copy()
    d = ImageDraw.Draw(im)
    measurement(d, t, points[i])
    a, b, st = next(row for row in segments if t < row[1])
    rows = st.split("|")
    y = (1454 if not 39.75 < t < 41.4 else 814) - 49 * (len(rows) - 1)
    for j, st in enumerate(rows):
        label = st.rstrip("。！，") + ("！" if st.endswith("！") else "")
        txt(d, (515, y + 100 * j), label, 78, white, 5, limit=875)
    return im


if __name__ == "__main__":
    cover()
    if "cover" not in sys.argv:
        for i in range(1296):
            sys.stdout.buffer.write(title(i).tobytes())

"""Typography and geometry-linked annotations for the vertical delivery test."""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from lines import segments
from PIL import Image, ImageDraw, ImageFont

base = Path("build/grip")
out = Path("review/EXP02_四吸盘送餐车")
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
        "星猫机械城    /    02",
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
    frame = Image.open(base / "cover.png").convert("RGBA")
    bg = frame.copy()
    bg.alpha_composite(fade([(0, 206), (472, 74), (707, 0), (1260, 0), (1640, 185), (1920, 201)]))
    d = ImageDraw.Draw(bg)
    ident(d)
    txt(d, (67, 323), "四个吸盘", 122, white, 3, "lm")
    txt(d, (65, 481), "送餐上20楼？", 146, orange, 3, "lm", 950)
    d.line((80, 1424, 245, 1424), fill=orange, width=10)
    txt(d, (77, 1516), "吸住了，怎么还在滑？", 75, white, 3, "lm", 910)
    bg.convert("RGB").save(out / "cover.jpg", quality=97, subsampling=0)
    for h, name in [(1440, "3x4"), (810, "4x3")]:
        # Reframe the hero and typeset again in each safe area.
        shift = (1920 - h) // 2
        if h == 1440:
            bg = frame.crop((0, shift, 1080, shift + h))
            bg.alpha_composite(fade([(0, 224), (399, 0), (1060, 0), (1440, 200)]).crop((0, 0, 1080, h)))
            d = ImageDraw.Draw(bg)
            txt(d, (59, 102), "星猫机械城   /   AI 虚构实验", 39, white, 2, "lm")
            txt(d, (55, 239), "外卖上20楼？", 137, orange, 3, "lm", 935)
            txt(d, (61, 1249), "四个吸盘，够吗？", 95, white, 3, "lm")
        else:
            bg = Image.new("RGBA", (1080, h), coal)
            scene = frame.crop((0, 211, 1080, 1709)).resize((607, 842), Image.Resampling.LANCZOS)
            bg.paste(scene, (462, -16))
            shade = Image.new("RGBA", bg.size, coal)
            shade.putalpha(
                Image.fromarray(
                    np.interp(np.arange(1080), [485, 607], [255, 0]).astype("uint8")[None, :]
                ).resize(bg.size)
            )
            bg.alpha_composite(shade)
            d = ImageDraw.Draw(bg)
            d.rectangle((57, 131, 174, 140), fill=orange)
            txt(d, (53, 242), "四个吸盘", 88, white, 2, "lm")
            txt(d, (53, 355), "送外卖上", 88, white, 2, "lm")
            txt(d, (46, 495), "20楼？", 128, orange, 2, "lm")
            txt(d, (55, 660), "星猫机械城  /  AI 虚构实验", 29, white, 1, "lm")
        bg.convert("RGB").save(out / ("cover-" + name + ".jpg"), quality=97, subsampling=0)


def project():
    pts = {}
    for row in (base / "points.txt").read_text().splitlines():
        if not row.startswith("@ "):
            continue
        _, i, *z = row.split()
        pts[int(i)] = np.asarray(z, float).reshape(-1, 2)
    assert len(pts) == 1152
    return pts


points = project() if (base / "points.txt").exists() else {}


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


def arrow(d, st, end, color):
    a, b = np.asarray(st), np.asarray(end)
    v = (b - a) / max(1, np.linalg.norm(b - a))
    x = np.array([-v[1], v[0]])
    line(d, a, b, color, 10)
    for k in (-1, 1):
        line(d, b, b - 27 * v + 17 * x * k, color, 9)


def readout(d, t, P):
    green = "#6affbf"
    warn = "#ff7150"

    def header(s, col=orange):
        txt(d, (72, 308), s, 59, col, 3, "lm", 850)

    if t < 4:
        txt(d, (69, 324), "电梯坏了", 93, orange, 3, "lm")
        if t >= 2.12:
            txt(d, (76, 431), "维修楼   /   目标 20F", 40, white, 2, "lm")
    elif t < 6.6:
        txt(d, (72, 265), "R02    /    四吸盘送餐车", 51, orange, 3, "lm")
    elif t < 9.25:
        header("玻璃内侧   /   交替落脚")
    elif t < 12:
        header("吸盘内部   /   降压", cyan)
        # Air paths converge on the center port.
        for phi in np.arange(0, 6.27, np.pi / 4):
            v = np.array([np.cos(phi), np.sin(phi)])
            for j in range(4):
                f = (j * 0.25 - (t - 9.25) * 0.74) % 1
                x, y = P[0] + v * (46 + f * 206)
                r = 3 + f * 5
                if t < 11.65 + f * 0.34:
                    d.ellipse((x - r, y - r, x + r, y + r), fill=cyan)
    elif t < 15:
        header("压差   /   压向玻璃")
        delta = P[0] - P[6]
        for k in [-1, 1]:
            end = P[0] + (P[7] - P[0]) * 0.97 * k
            arrow(d, end - delta * (0.69 + 0.18 * np.cos(t * 6)), end, orange)
        tag(d, 734, 483, "玻璃", cyan, 40)
        dashed(d, (734, 542), P[0] + (P[7] - P[0]) * 0.43, cyan)
    elif t < 18.5:
        header("停在墙上   /   受力示意", white)
        pos = P[4]
        arrow(d, (pos[0] - 58, 681), (pos[0] - 58, 475), cyan)
        tag(d, pos[0] - 225, 554, "静摩擦力", cyan, 47)
        arrow(d, (pos[0] - 58, 1199), (pos[0] - 58, 1325), orange)
        tag(d, pos[0] + 68, 1283, "重力", orange, 47)
    elif t < 21:
        header("变量  01    /    油膜")
    elif t < 24:
        header("密封正常   /   4 只", green)
        for k in range(4):
            if 0 <= t - 21.15 - 0.31 * k < 0.3:
                ring(d, P[k], 81 + 110 * (t - 21.15 - 0.31 * k), green)
    elif t < 26.8:
        header("打滑   /   摩擦力不足", warn)
        if t < 25.25:
            arrow(d, (133, 688), (133, min(1205, 814 + 347 * (t - 24))), warn)
    elif t < 30:
        floor = min(19, 1 + int(max(t - 26.97, 0) * 7.4))
        txt(d, (67, 336), f"{floor:02d} F", 105, orange, 3, "lm")
        txt(d, (72, 450), "干燥玻璃   /   时间压缩", 42, white, 2, "lm")
    elif t < 32.5:
        header("19 F   /   玻璃接缝" if t < 31 else "19 F   /   密封失效", orange if t < 31 else warn)
    elif t < 35.5:
        header("变量  02    /    漏气", warn)
        for k in (-1, 1):
            arrow(d, (540 + 428 * k, 960), (540 + 245 * k, 960), warn)
            for j in range(8):
                a = (t * 1.06 + j / 8) % 1
                x = 540 + k * (221 - 190 * a)
                y = 960 + 13 * np.sin(j * 1.7 + t * 3)
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=warn)
    elif t < 38:
        header("假设剩余三脚足以承重", green)
    elif t < 41:
        header("跨过接缝" if t < 39.61 else "重新密封", orange if t < 39.61 else green)
    elif t < 43.5:
        header("20 F   /   已抵达窗外", green)
        txt(d, (72, 404), "楼层跳转   ·   时间压缩", 39, white, 2, "lm")
    elif t < 45.5:
        header("新消息   /   订单备注")
    else:
        header("20 F   /   室内视角")
        if t < 46.09:
            return
        p = P[4]
        tag(d, p[0], 639, "窗外", cyan, 47)
        tag(d, 795, 639, "门口", orange, 47)
        dashed(d, (p[0] + 98, 639), (694, 639))
        if t >= 46.48:
            txt(d, (518, 1554), "订单还没完成", 51, orange, 2)


city_points = {}
for row in Path("build/city/points.txt").read_text().splitlines():
    if row.startswith("@ "):
        _, j, *xy = row.split()
        city_points[int(j)] = np.asarray(xy, float).reshape(-1, 2)


def cityshot(d, j):
    _, tower, _, window, _, _, _, _, east, base, _ = city_points[j]
    if j < 64:
        txt(d, (70, 290), "01   /   百米试验桥", 56, orange, 3, "lm")
        ring(d, east, 21, cyan)
        line(d, east, east + [-121, -145], cyan, 4)
        tag(d, east[0] - 175, east[1] - 169, "东岸", cyan, 39)
        tag(d, 795, tower[1] - 105, "维修楼", white, 38)
    elif j < 111:
        txt(d, (70, 303), "02   /   桥头维修楼", 59, orange, 3, "lm")
    elif j < 144:
        txt(d, (70, 303), "电梯停运", 67, "#ff775a", 3, "lm")
    elif j < 203:
        txt(d, (70, 303), "一号   /   抵达维修楼", 57, orange, 2, "lm")
    else:
        tag(d, 760, window[1] + 49, "窗外已通", cyan, 43)
        line(d, window, [647, window[1] + 49], cyan, 5)
        ring(d, window, 16, cyan)
        tag(d, 747, 1168, "门口未通", orange, 42)
        dashed(d, [base[0], 1298], [base[0], window[1] + 24], orange)
        tag(d, 506, 1567, "下一项工程   /   你选哪条路？", white, 44)


sheet = fade([(0, 169), (468, 0), (1240, 0), (1518, 142), (1920, 206)])
ident(ImageDraw.Draw(sheet))


def title(i):
    t = i / 24
    im = sheet.copy()
    d = ImageDraw.Draw(im)
    if 4 <= t < 10 or t >= 54:
        cityshot(d, i - 96 if t < 10 else i - 1152)
    else:
        j = i if t < 4 else i - 144
        readout(d, j / 24, points[j])
    _, _, st = next(row for row in segments if t < row[1])
    rows = st.split("|")
    y = (1520 if 30 <= t < 32.8 else 1442 if t < 52 or t >= 54 else 1400) - 47 * (len(rows) - 1)
    for j, st in enumerate(rows):
        label = st.rstrip("。，")
        txt(d, (516, y + 94 * j), label, 76 if t < 52 or t >= 54 else 101, white, 5, limit=876)
    return im


if __name__ == "__main__":
    cover()

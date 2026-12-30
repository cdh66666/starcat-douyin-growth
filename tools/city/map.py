"""Render a matched-camera district comparison. Only use generated scenery."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, "tools/grip")
from titles import city_points, coal, cyan, line, orange, ring, tag, txt, white

base = Path("build/city")


def shot(i):
    im = Image.open(base / f"city{i}.png").convert("RGB")
    return ImageEnhance.Contrast(im).enhance(1.18)


im = Image.new("RGB", (1920, 1440), coal)
old, now = shot(265), shot(264)
im.paste(now.crop((0, 197, 1080, 1637)), (0, 0))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1080, 154), fill=coal)
txt(d, (53, 64), "星猫机械城", 63, white, 1, "lm")
txt(d, (1050, 69), "东岸  /  区域图  02", 39, orange, 1, "rm")
bridge, tower, lift, window, box, robot, rail, west, east, foot, truck = city_points[264] - [0, 197]
for a, b, label, col in [
    (west, (201, 1176), "西岸  ·  起点", white),
    (bridge, (554, 968), "BR01   百米试验桥", orange),
    (rail, (217, 532), "RR01   高架铁路", white),
    (tower, (704, 270), "T01   维修楼", cyan),
    (east, (847, 800), "东岸  ·  桥头", orange),
]:
    line(d, a, b, col, 4)
    ring(d, a, 13, col)
    tag(d, b[0], b[1], label, col, 36)
d.rectangle((0, 1280, 1080, 1440), fill=coal)
txt(d, (52, 1336), "一号抵达楼下，二号停在 20 楼窗外。", 45, white, 1, "lm")
txt(d, (54, 1403), "AI 生成   /   虚构城市场景   ·   透视视图，非测绘图", 28, cyan, 1, "lm")
d.line((1080, 46, 1080, 1394), fill="#334456", width=2)
for i, (scene, label, c) in enumerate(
    [(old, "01    百米试验场", white), (now, "02    新增桥头维修楼", cyan)]
):
    y = 50 + 498 * i
    txt(d, (1137, y + 26), label, 42, c, 1, "lm")
    im.paste(scene.crop((360, 449, 1080, 845)).resize((731, 402)), (1135, y + 75))
txt(d, (1135, 1107), "L01   /   电梯停运", 48, orange, 1, "lm")
txt(d, (1135, 1196), "工具箱已到，订单仍未完成。", 43, white, 1, "lm")
txt(d, (1135, 1293), "修电梯，还是装传菜梯？", 50, white, 1, "lm")
txt(d, (1137, 1387), "W20    →    门口     /     路线待定", 33, cyan, 1, "lm")
im.save("world/east-bank.jpg", quality=96, subsampling=0)
im.thumbnail((960, 720))
im.save(base / "map.jpg", quality=92)

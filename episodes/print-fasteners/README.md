# 3D 打印件的螺丝孔，一拧就裂怎么办？

星猫 DIY · 46 秒竖屏审片。AI 辅助编程生成的三维剖面动画、离线合成普通话与程序合成机械声。无实拍、无拉拔试验或扭矩试验。本片尚待审核。

[播放仓库预览版](preview.mp4) · [封面](cover.jpg) · [可编辑字幕](captions.srt) · [配音文本及入点](lines.txt) · [质检记录](QA.md)

## 镜头与选型

|秒|画面|需要观众记住的事|
|---|---|---|
|0–3.2|内六角螺钉转动，打印孔柱开裂|发现异常阻力就先停手。橙色突出裂口。|
|3.2–10|剖开孔柱，对比螺纹与底孔|底孔偏小或壁薄都有风险。检查打印后的实际孔径，给孔周围留足实体材料。|
|10–18.5|塑料内螺纹啮合，丝锥切入再退出|轻载、少拆装可考虑直接攻丝。底孔应匹配丝锥和材料。|
|18.5–31.5|螺丝反复旋入铜嵌件，随后演示嵌件安装|经常拆装可在适合热熔的热塑性打印件上用铜嵌件。按具体嵌件的图纸留孔，留意深度、壁厚和材料。固定工件，使用合适的热压头，注意防烫，冷却后再装。|
|31.5–39.6|螺栓穿过两层，镜头翻到背面，垫片和螺母就位|背面须有装配与工具空间。平垫片增大承压面积，仍须控制预紧力。|
|39.6–46|同视角复看三种连接|按受力、拆装频率和背面空间做选择。|

图示尺寸、转速、裂口形变、热压及冷却时间均为演示。螺纹和嵌件内部做了简化。红橙色为视觉强调，不代表温度读数。实际性能还与层间结合、打印方向、孔周结构和材料有关。

### 参考

- [SPIROL · 热装嵌件的底孔设计](https://my.spirol.com/resources/white-papers/how-to-design-the-proper-hole-for-heat-ultrasonic-inserts/)
- [Prusa · 打印件用热熔螺纹嵌件](https://www.prusa3d.com/product/threaded-inserts-set-short-200-pcs/)

## 云端复现

在本目录执行。需要 Linux、G++（OpenMP）、FFmpeg（含 libx264）、Python、NumPy、SciPy、Pillow、Noto Sans CJK Bold、sherpa-onnx 2.0.4。浏览器检查使用 Playwright 与系统 Chromium。

1. 建立 `build/`，将 [离线语音模型](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2) 解压到该目录，保留模型文件夹名。模型及字体未随仓库分发。
2. `python voice.py && python mix.py` 生成 11 段合成语音、混音和音效。竖线表示句内停顿。
3. `bash raw.sh` 编译三维渲染器。内部采样 1440 × 2560，缩至 1080 × 1920。需要修改几何或机位时，在 render.cpp 的 stage 函数按时间查找。
4. `bash encode.sh` 合成字幕与音画，生成 final.mp4、cover.jpg、captions.srt。
5. `python check.py && python ../../tools/play.py final.mp4 46`。前者沿用仓库的解码和格式检查，后者以正常速度播放。不同编码器版本与 CPU 可能改变文件哈希。


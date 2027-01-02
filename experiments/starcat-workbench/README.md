# 星猫工作台 · 同场景 3D 人物测试

[完整 Blender 工程](Starcat-Workbench.blend) · [工作台](sc-workshop.jpg) · [正面和 45°](sc-portraits.jpg) · [骨骼](sc-rig.jpg) · [按压动作](sc-sequence.jpg)

Blender 4.3.2 实测回读，工程内置网格、曲线、骨架、材质、动作和检查机位。无外链图像，无人物插件依赖。打开工程停在 21 帧，选择 01 工作台相机，用 1、11、21 帧核对动作。另有正面、45° 和接触特写相机。材质以 Cycles 渲染为准。人物为工作台专用上半身，基础控制网格 10,000 个四边面，骨架 52 根骨骼。眼部与毛发使用三维网格和曲线，肖像仅作造型参考。

## 验收结论

同一人物和按钮的空间关系通过静帧检查。手腕和食指随前臂骨骼运动，根据细分后的手指最低点求出每个整数姿态的键帽位置，再更新弹簧及灯光。第 1 帧间距约 24.16 mm，第 11 帧键程约 0.83 mm，第 21 帧压下约 9.30 mm。接触姿态保留小于 0.001 mm 的数值余量。21 个整数姿态中手部与开关总成 195 个网格的 BVH 检测未发现相交。此项只覆盖开关周围的手部表面和网格零件，未覆盖曲线弹簧、衣物、发丝或帧间插值。运动是位置驱动示意，未进行力学仿真。

未达到写实成片门槛。发束偏整齐，皮肤较平，眉眼和嘴角仍有数字角色感，视线未完全落在按钮上。左手缺少动作目的，衣物仅适配当前姿态。眼睑和微笑形态键为后续调整入口，睫毛尚未联动验证。本次保留静帧及检查用关键姿态，未输出成片。系列仍按 [STYLE](../../STYLE.md) 执行，优先原题清单。

[接触数据](contact.json) · [网格统计](dimensions.json) · [最终文件回读与 SHA-256](readback.json)

复用既有星形按钮结构，重建齐平发光嵌件。全景采用修正后垂发和最终摄影机，头像及接触图取自同一工程修正垂发前的检查机位。三组按键图选取标记姿态。后续对中间姿态做逐帧高度校正。CPU Cycles / AgX，未发现 GPU，未重复测试软件 EEVEE。工作台 705 × 900，21 样本上限，25.23 s。正面 630 × 816，22 样本，21.97 s。45° 21 样本，28.47 s。手部三帧各 14 样本，共 22.24 s。以上是单镜渲染计时，不含加载、降噪和检查。

## 资产来源与复现

- [MPFB2 指定快照](https://github.com/makehumancommunity/mpfb2/tree/3527e72fdb70c4f2669ba8456e906bcc01eea982) 中的 base.obj、成年女性和局部变形目标、Mixamo 命名的内置骨架及权重均属 MPFB2 自带数据，按 [LICENSE.md C、D 节](https://github.com/makehumancommunity/mpfb2/blob/3527e72fdb70c4f2669ba8456e906bcc01eea982/LICENSE.md) 为 CC0 1.0。未导入 Adobe 人物或动作，未打包 MPFB 插件代码。
- 毛发、服饰、材质、场景与灯光由项目代码生成。复用本仓库网格与星形键函数。没有照片贴脸、驱动视频或手部素材。
- 从本目录空构建复现时，将该快照解包到 mpfb2-master/，将 Intel [Open Image Denoise 2.3.3](https://github.com/RenderKit/oidn/releases/tag/v2.3.3) Linux 发行版解包到 oidn-2.3.3.x86_64.linux/。使用 Python 3、Pillow、SciPy、NumPy、Noto Sans CJK Bold 和 Blender 4.3.2。

```bash
set -e
blender -b -t 8 --factory-startup --python-exit-code 1 -P studio.py -- master
blender -b Starcat-Studio.blend --python-exit-code 1 -P verify.py
blender -b Starcat-Contact.blend --python-exit-code 1 -P polish.py
python3 finish.py front angle press reach touch workshop
python3 check.py
blender -b Starcat-Workbench.blend --python-exit-code 1 -P play.py
```

只需要打开场景时，下载 Starcat-Workbench.blend 即可。复现命令会重建本目录的同名输出，请使用独立工作副本。

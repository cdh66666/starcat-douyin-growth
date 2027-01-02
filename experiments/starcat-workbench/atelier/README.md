# 星猫工作台 · 女主近景精修试验

[原工程与许可](../README.md) · [可直接打开的 Blender 文件](Starcat-Atelier.blend) · [实测数据](look-qa.json)

![正面和侧向 45 度，各行左为原版，右为精修](Starcat-Look-AB.jpg)

## 结论

第 21 帧沿用原机位、焦距和 630 × 816 画幅。新版同时调整材质、灯光、局部造型、采样与景深，无法把变化归功于单一变量。两次 Cycles CPU 正式出图分别用了 38.182 秒和 43.187 秒，计时仅覆盖 Blender 渲染及写图。采样上限从 22 / 21 调至 43 / 38，光圈调到 f/1.34，使用 AgX 和 OIDN 降噪。

- 头发改为 10,134 条曲线，补分缝、碎发和眉睫，挪出银星夹的轮廓。侧光下的长发仍显得过于整齐。
- 角膜高光和棕色虹膜分层，沿眼睑放置泪线。45 度看眼角、眼白边缘仍偏硬，眼神与嘴角表情不够自然。
- 皮肤结合程序化色差、粗糙度、微凹凸和次表面散射。颊部高光柔和了，但人中、唇缘和嘴角的立体结构仍需雕刻。未达到实拍人像标准，保留静帧，暂停整段渲染。

重新打开工程后验证 52 根骨骼、双眼结构、头发数量和外部依赖。比对原工程 21 个姿态的指尖到键帽竖向间隙，均非负且与原记录相差小于 0.0001 mm。这项检查只覆盖原按键接触指标，不能排除其他部位的碰撞，也未验收动态发丝。

## 复现

使用 Blender 4.3.2，系统 Python 配备 NumPy、SciPy、Pillow，Linux 安装 Noto Sans CJK。把 Intel Open Image Denoise 2.3.3 解压到当前 atelier 目录下的 oidn-* 子目录。以下操作会重新生成同名产物，建议在干净副本内执行。

```sh
mkdir -p build
blender -b ../Starcat-Workbench.blend -t 8 --python-exit-code 1 -P portrait.py -- detail
python3 ../finish.py iris temple
blender -b Starcat-Atelier.blend -t 3 --python-exit-code 1 -P look_play.py
python3 look_check.py
```

将 detail 换为 quick 可只输出两个低采样预览。生成脚本从原工程开始运行，随机种子 415。请勿在已精修的副本上重复叠加脚本。

沿用原工程的 MPFB2 人体基础资产，见 [MPFB2 许可与 CC0 资产说明](https://github.com/makehumancommunity/mpfb2/blob/3527e72fdb70c4f2669ba8456e906bcc01eea982/LICENSE.md)。新增曲线、材质、灯光和造型由脚本生成，未引入其他第三方角色资产、照片贴图或外链库。

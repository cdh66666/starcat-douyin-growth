# 六角槽止转 · 两组同机位材质试验

![左边为原版，右边为试验版。第一行看螺母内孔和棱边，第二行看六边间隙和标记。](compare.jpg)

**结论**　保留 Embree 快速预演。试验版最有用的镜头是下排，螺母外沿的暗缝、螺丝端面的高光和止转色标能同时看清。上排内孔的层次更清楚，但底面偏暗，板上有反光噪点，原版轮廓更干净。下一次优先压低底板反射、用大面积白卡提亮螺母底面。当前只验收两组静帧，不据此启动整片渲染。

## 实测

两版都从 [stage.cpp](../../episodes/hex-pocket/stage.cpp) 取同一时刻的网格、顶点法线、焦点、视角和构图。源码 Git blob 为 `beba47f748b8367de563850c8a9c71b00a2b84b4`。保留原有倒角和标记，同排使用相同裁切，第一排从 466 像素方形放大，第二排原尺寸。原始画幅均为 630 × 1120。试验同时改变材质、光源、景深和色彩，不能用来单独归因某个渲染器或参数。

|帧 / 24 fps|三角面|原版用时|试验用时|原版 PNG 字节|试验原始 PNG 字节|试验调色 PNG 字节|
|---|---:|---:|---:|---:|---:|---:|
|172 / 7.17 秒|14,616|0.191 秒|7.024 秒|693,766|1,182,359|410,608|
|261 / 10.88 秒|48,444|0.173 秒|9.293 秒|670,287|1,310,101|570,326|

CPU 单次耗时。A 统计启动原程序到取回 RGB，OpenMP 8 线程，原程序 Embree 设备配置 4 线程，2 样本。B 统计 8 线程 Cycles 的 render 调用含写 PNG，不含启动 Blender、导入网格、调色和拼图。两者并非等条件性能基准。最终拼图 496,199 字节。完整哈希与亮部统计见 [measurements.json](measurements.json)，a、b、c 依次为原版、试验原始、试验调色。中间文件仅在本地生成。

## 复用方式

1. 三个既有工程共用相近的光追逻辑。原版以手写反光和深度模糊塑形。保留原有装配时序，`bridge.cpp` 只导出网格、法线、材质号对应的参数与相机。导入时按法线修正三角形绕序。二进制格式仅供同一机器上的两个程序交换。
2. `preset.json` 的 light_rig 每项依次为名称、位置、宽高、功率和 RGB。灯光从板下照入，暖主光给黄铜，冷条灯勾边，背灯和大面补光分离暗部。按原场景尺度配置，换模型须同步调整灯距和面积。镜头采用 36 mm 水平画幅、96.48 mm 焦距、f/1.45，景深与旧版屏幕模糊不同。
3. `studio.py` 把原片的两种金色映射到 Principled 金属度 0.96、粗糙度 0.244，蓝绿色涂层粗糙度 0.395。原模型螺母已有 0.054 场景单位的上倒角，着色器再以 0.006 半径、3 样本软化局部法线，不改变实体尺寸。加入低强度微表面凹凸。噪声坐标在整套网格上取样，连续运动前要检查纹理是否滑动。
4. Blender 4.3.2 使用 AgX、中高对比、曝光 +0.26，最大反弹 3，自适应采样 6–24，阈值 0.055。启用 Persistent Data，逐帧换网格，未单独测缓存收益。关闭内置降噪。`play.py` 对两张 B 图统一做离群点抑制、保边平滑、曲线、饱和度和青色亮度修正。观察小字和高光是否被滤掉，静帧滤波不能保证连续帧无闪烁。
5. 动作模板沿用原片。圆槽中两道标记同转 → 换六角槽 → 对齐入槽 → 螺母标记停下，螺丝继续转 → 缝隙收紧。`shots` 记录四个观察点，只有 `frames` 指定的两帧参与本次计算。模型假设另有装配夹具，槽形只说明止转。

## 离线复现和验收

从当前目录执行，需 Linux、g++、Embree 4 开发头与 libembree4.so.4、Blender 4.3.2 含 Cycles、Python 3、NumPy、SciPy、Pillow、Noto Sans CJK。源文件默认在仓库相对路径，可用 STAGE 指定相同文件。原动画固定 24 fps。

```sh
python3 baseline.py
blender -b -t 8 --factory-startup --python-exit-code 1 -P studio.py
python3 play.py
python3 check.py
```

本次检查通过。每张尺寸一致、非空、RGB 三通道同时达到 253 的像素低于 3%，且 A/B 文件哈希不同。拼图缩至 688 × 866 再目检。快速验收先看槽口有没有被挡、标记和缝隙能否分辨，再看高光是否抢眼。若静帧通过，后续另做短时间静音预览，必须看得出哪一个停、哪一个转、缝隙怎样变，确认没有跳帧或闪烁后再考虑整片。此处无视频、无实物测试。

## 官方参考

- [Embree 的光线求交职责](https://github.com/RenderKit/embree/blob/master/doc/src/overview.md)
- [Principled BSDF 的金属度和粗糙度](https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html)
- [色彩管理及 AgX](https://docs.blender.org/manual/en/4.5/render/color_management.html)
- [几何倒角与边宽](https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/bevel.html)
- [Cycles 自适应采样与降噪](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html)
- [Cycles 持久化数据](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/performance.html)

Blender 参考手册为 4.5，运行版本为 4.3.2。上表采用实际运行记录。


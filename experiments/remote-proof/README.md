# 星猫一分钟 · 红外与无线电的同指令对照

[9.8 秒样片](proof.mp4) · [新旧同机位](compare.jpg) · [新车两种引擎](engines.jpg) · [前轴剖面与转向](geometry.jpg) · [逐帧数据和 SHA-256](QA.json)

本次仅验证 9.8 秒样片。选两辆外形相同、接收方式不同的小车，分别按下前进键。左侧假设直达光被不透近红外的非金属板拦下，漫反射不足以触发。右侧假设穿透后的接收功率仍足够。一般情况下红外遥控需要接收窗得到足够的光，无线电遥控通常不要求直视。非金属也可能衰减无线电，金属会影响射频。窄光束和扩散波前说明这次装置的方向性与传播路径，二者都是电磁波，都能反射、衍射。圆环不是测量出的天线场型。波长差本身不能判定能否穿过某种材料。

- 红外选取 940 nm，Vishay [General Description](https://www.vishay.com/docs/80073/general.pdf) 和 [Data Formats](https://www.vishay.com/docs/80071/dataform.pdf)。
- [Sony 红外接收窗示例](https://www.sony.com/electronics/support/televisions-projectors-lcd-tvs-android-/k-85s30c/articles/00229314) 与 [Spektrum 2.4 GHz 车型遥控](https://my.spektrumrc.com/Products/Default.aspx?ProdId=SPMSLT300)。
- 空气中以真空光速近似，299792458 / 2.4e9 ≈ 0.1249 m，约为 940 nm 的 132887 倍。短短长是同一逻辑指令的虚构教学图示，不代表厂商码表、调制方案或载波周期。设备通过本机电池和电机完成动作。

## 几何证据

旧版在转向 0.40 rad 时，右前轮局部轴向 −0.14、向前 0.36 的点变换到世界坐标约 (0.71086, 1.26206, 0.429)。该点在轮胎倒角内，也在半宽 0.74 的底盘圆角内。旧版前轴仍沿 X，车轮与轴错开。此外，旧版 band 在轴向 X 分量降至 0.9 以下时选择 X 作为径向基向量，此时与倾斜轮轴不正交，另一径向基向量也未归一。0.46 rad 时圆柱畸变明显。旧版 A 图直接调用原 car 函数复现。

新车用 Blender 原生车壳放样、开式轮拱、倒角、带凹槽的旋转胎面和同支点短轴。轮轴沿局部 X，转向绕 Z，直行转角为负行程除以 0.415。剖面来自前轴中心附近 y=1.075001 的三角面切线。建模比例为每单位 50 mm。

- 25 个均匀转向姿态覆盖 ±0.46 rad，另按实际去壳行驶镜头的 62 帧复算，含首、中、尾。静态外壳也参与测试。每组将整个轮组变换后以 Blender BVHTree 对比求值后的车身、固定轴座、支承件和车载组件。四个轮组均未检出与上述网格的表面交叉。QA.json 的第 25–86 项对应行驶第 0–61 帧，编号从 0 开始。
- 轴毂配合不作为碰撞。转轴中心线偏差小于 0.0001 mm。解析胎面切地，三角化后的最大离地量 0.002754 mm，最低读数 −0.000001 mm 在浮点容差内。只检验离散姿态和给定网格，未验证受力变形、每个车身内部零件的配合、制造公差或所有连续姿态。
- 新旧对照固定焦距、目标点、观察角度和输出尺寸。模型和灯光同时升级，不把差异全部归因于工具。另固定新版几何与灯光比较 EEVEE 和 Cycles。本机未发现 /dev/dri，EEVEE 报 EGL 警告后仍完成输出。首帧包含初始化，采样和并行负载不同，不能当作通用性能基准。

## 复现与验收

Linux、Blender 4.3.2、NumPy、Pillow、Noto Sans CJK、FFmpeg、g++、Embree 4 开发库。工作目录为本目录。仅 baseline.py 需要 Embree 和相邻的历史项目。首次运行前可将 Embree 头置于系统路径或 build/dev/usr/include。以下命令的顺序应保留，drive.py 同进程先隐藏车壳做结构演示，再以去壳状态行驶。

```sh
python3 baseline.py
blender -b -t 8 --factory-startup --python-exit-code 1 -P desk.py
blender -b -t 8 --factory-startup --python-exit-code 1 -P drive.py -- cut race
blender -b -t 4 --factory-startup --python-exit-code 1 -P validate.py
blender -b -t 5 --factory-startup --python-exit-code 1 -P model.py -- compare eevee
python3 play.py
python3 check.py
```

阶段用时为光线追踪或图像合成调用区间，含图像写入。720 方图旧版 0.505 / 0.458 秒，新版 Cycles 19.227 / 16.320 秒，新车 EEVEE 首帧 22.573 秒。样片台面 18.452 秒、去壳 11.030 秒、行驶 138.247 秒、最后编码合成 26.372 秒。台面和拆解为固定三维镜头配投影示意动画，行驶段逐帧真实渲染。帧尺寸依次为 900×1600、720×1280、450×800，统一输出 H.264 900×1600，20 fps，无音轨。解码核对 196 帧并抽看 12 帧。尾段暗部仍有噪点，光照随路径变化，解码说明停留短。尚未达到整片质量门槛，未扩展长片。
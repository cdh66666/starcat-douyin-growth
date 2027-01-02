# 星猫一分钟 · 同按前进，怎么只跑了一辆？

[60 秒审片](signal.mp4) · [封面](cover.jpg) · [24 帧回读](frames.jpg) · [灯光与降噪对比](light.jpg) · [验收记录](report.json)

独立科普片，AI 三维示意，720 × 1280，20 fps，原创按键、接触和马达音效，无旁白和音乐。沿用[样片](../README.md)的车轮、底盘、相机轨迹和障碍板。首镜对照两辆外观相同、接收方式不同的示例车。

| 秒 | 静音观看要点 |
|---|---|
| 0–5 | 同一块板，直射红外被挡住，另一辆收到无线电指令后驶出。 |
| 5–13 | 按键下移，导电片接通两侧触点。用短、短、长代表前进。 |
| 13–23 | 红外灯闪烁。模拟两种编码，电视依次增减音量。 |
| 23–35 | 天线与波前、同一障碍、波长换算。 |
| 35–41 | 接收器恢复数据，将三段信号与前进和停止的码表对照。 |
| 41–52 | 取走车载电池，接收器和电机都没电。恢复供电后展示电机位置。 |
| 52–60 | 去壳行驶，最后展示部分手机镜头能拍到红外闪光。 |

## 表达边界

- 这里选择阻断直射红外、且在当前距离下 2.4 GHz 接收余量足够的非金属板。红外也可能反射到达，射频也可能被屏蔽或衰减。两者都是不可见电磁波。动画只示意传播，不是模拟场强或测试实物。
- 以 940 nm 发射器举例，空气中 2.4 GHz 波长约 125 mm，约为 0.00094 mm 的 13.3 万倍。图中不按比例显示。短长码是教学约定，省略配对、校验等细节，不代表商用协议或实际载波的闪烁速度。
- 接收、供电、传动为简化示意。镜头含静态三维近景上的推近和二维讲解叠层。开关、起步和行驶使用逐姿态渲染。手机镜头的滤光能力不同，没拍到闪光不能单独证明遥控器损坏。
- 参考 [Vishay 红外资料](https://www.vishay.com/docs/80073/general.pdf)、[数据格式](https://www.vishay.com/docs/80071/dataform.pdf)、[Sony 手机相机检查](https://www.sony.com/electronics/support/televisions-projectors-lcd-tvs-android-/k-85s30c/articles/00229314)、[Spektrum SLT3](https://my.spektrumrc.com/Products/Default.aspx?ProdId=SPMSLT300)。

## 同机位验证

行驶第 38、49、61 帧固定几何和每像素 7 样本上限。保留前 30 帧，后 32 帧让棚灯随车轴平滑移动，最后按局部方差控制空间滤波。在第 61 帧车身窗口平均灰度由 57.59 提高到 80.24，路面小块高频残差标准差由 9.877 变为 4.436。该指标也包含纹理，微小胎纹可能被抹平。没有提升整片采样。

[沿用的网格检查](../geometry.jpg)覆盖 25 个转角和 62 个行驶姿态，检查轮组与固定结构，排除设计轴接。此次核对运动参数与原 BVH 记录一致，87 姿态未检出相交，最大离地间隙 0.002754 mm。该检查只覆盖采样姿态。主镜前进复用其中第 16 至 38 帧。成片回读全部 1200 帧，核对起步左右差分、音量变化、去电池、镜头闪光与音轨峰值。24 帧抽看见上。

本次新增跟灯帧累计 52.158 秒，40 个插镜及测试帧累计 148.433 秒，合成编码 79.63 秒。分项有并行，未计旧缓存和人工检查。文件大小、校验和与原始读数见 report.json。

## 复现

在独立工作副本的 experiments/remote-proof 目录运行。Blender 4.3.2 Cycles、AgX，Linux Noto Sans CJK Bold、Python 3、Pillow、NumPy、SciPy、FFmpeg 和 ffprobe。已有同版样片缓存可跳过前三条 Blender 命令，修改几何需使用新缓存。先检查测试图与静音小样，再决定是否编码。

```bash
set -e
shot() { blender -b -t 8 --factory-startup --python-exit-code 1 -P "$@"; }
shot desk.py
shot drive.py -- cut race
shot validate.py
shot edition/tracking.py -- test
python3 edition/noise.py
shot edition/tracking.py
for insert in pair macro lens; do shot "edition/$insert.py"; done
python3 edition/effects.py
python3 edition/film.py test
python3 edition/film.py sample
# 检查 build/test-minute.jpg 和 build/motion-test.mp4
python3 edition/film.py
python3 edition/check.py
```

本地输出 signal.mp4、cover.jpg、frames.jpg、light.jpg 和 report.json 均在运行目录，仓库将本次审片副本置于 edition/ 以便版本隔离。

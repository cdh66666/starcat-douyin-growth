# 星猫一分钟 · 同一块挡板，怎么只拦住了电视？

[封面](cover.jpg) · [24 帧检查图](frames.jpg) · [测量及文件哈希](qa.json)

60 秒独立审片。前 5 秒同屏对照。5–15 秒从按键触点到编码。15–28 秒观察红外脉冲和音量条。28–45 秒拆开模型车，分别看接收、舵机转向、电调与电机。45–55 秒保持油门、移开车载电池再接回。最后 5 秒用手机取景示意观察红外灯。无音乐、无旁白，分步字幕和程序合成音效。

### 物理边界

本例选传统红外电视遥控器和 2.4 GHz 模型车。假设挡板不透近红外且接收窗得不到足够反射光。无线电穿过某些非金属障碍后仍可被接收，金属、距离、干扰等均可影响效果。数字、脉冲、时序、波纹和元件高亮均为教学示意。车轮的机械能来自车载电池经电机转化，遥控信号承载控制信息。断电演示假设遥控器保持发送，恢复供电时省略初始化、配对和油门保护流程。真实设备请按说明操作。部分手机会滤掉红外光。

- [Sony 红外电视遥控器](https://www.sony.com/electronics/support/televisions-projectors-lcd-tvs-android-/k-85s30c/articles/00229314)
- [Vishay 红外编码](https://www.vishay.com/docs/80071/dataform.pdf)
- [Spektrum SLT3 2.4 GHz 地面遥控系统](https://my.spektrumrc.com/Products/Default.aspx?ProdId=SPMSLT300)

### 复现

Linux、g++、Embree 4 开发文件、Blender 4.3.2、FFmpeg、Python 3、NumPy、SciPy、Pillow、Noto Sans CJK。预留 4 GB 空间。复用相邻目录 hex-pocket 的渲染核心、hex-lock 的 AgX 查找表生成器和 ir-remote 的电视遥控器。minute.h 提供车型、摇杆、接收模块、电池和动画。成片由下列命令本地生成，仓库不含 MP4。

```sh
python3 make.py
python3 render.py test
python3 test.py
python3 render.py
python3 play.py
python3 check.py
```

### 本次验收

静音节奏测试 3.75 秒，渲染用时 19.89 秒。随后缩短车程，调整全景和取电池方向。完整渲染含并排画面额外素材耗时 143.19 秒，合成与编码 23.65 秒，不含编译和检查。540 × 960 双采样，Lanczos 放大为 1080 × 1920。H.264，24 fps，AAC。成片 13,887,211 字节，解码 1440 帧。抽看首尾、按键闭合、电视音量、转向和断电对照。音量区域绿色像素 202、410、626、410，对应 3、6、9、6 格。车轮场景平均逐帧变化 1.358、0.765、1.618，含运镜，不用作轮速测量。手机取景中红外灯按键时有明灭变化。此为三维动画演示，未做实物测试。

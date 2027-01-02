# 星猫一分钟 · 红外遥控器，竟是支看不见的手电筒

[18 秒审片](remote.mp4) · [封面](cover.jpg) · [12 帧动作](frames.jpg) · [验收](qa.json)

本片仅演示传统红外遥控器。手电筒是比喻，发射管发出人眼看不见的近红外光。电视根据调制信号中的编码识别命令。画面中的波纹、亮度、传输时间与按键节奏均为示意，不对应实际协议或载波频率。假定挡片不透近红外，接收窗没有得到足够的反射信号。真实使用中反射光也可能让电视响应。蓝牙和射频遥控不在本示例范围内。

- [Sony 红外遥控与接收窗方向](https://www.sony.com/electronics/support/televisions-projectors-lcd-tvs-android-/k-85s30c/articles/00229314)
- [Vishay 红外遥控数据格式及脉冲编码](https://www.vishay.com/docs/80071/dataform.pdf)

## 复现

在此目录运行。Linux、Blender 4.3.2、Embree 4 开发头与 libembree4.so.4、g++、FFmpeg、Python 3、NumPy、SciPy、Pillow、Noto Sans CJK，预留 1.5 GB 临时磁盘空间。渲染器来自 ../hex-pocket/stage.cpp，AgX 变换来自 ../hex-lock/lut.py。remote.h 独立定义遥控器、电视、挡片、发射与响应时序。程序合成按键和滑动声，无配乐和人声。

```sh
python3 make.py
python3 render.py preview
python3 render.py
python3 play.py
python3 check.py
```

## 本次检查

360 × 640 静音预演取每四帧中的一帧，按 24 fps 播放 4.5 秒。首次预演发现挡片标记没有跟随，修复后复查通过，用时 4.75 秒。最终 720 × 1280 双采样渲染用时 75.58 秒，合成与 Lanczos 放大编码用时 5.78 秒。未计编译和检查时间。

1080 × 1920，H.264 yuv420p，AAC，24 fps，解码 432 帧。检查第 10、145、236、288、352、422 帧音量条区域的绿色像素，分别为 253、252、503、760、511、762，与 3、3、6、9、6、9 格一致。抽帧核对开盖、遮挡、撤挡、加减键和接收窗。此为三维动画审片，非真实设备性能测试。
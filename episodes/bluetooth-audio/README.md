# 星猫一分钟 · 为什么蓝牙耳机不用线就能听歌？

[高清 MP4](final.mp4) · [轻量 MP4](lite.mp4) · [封面](cover.jpg) · [可编辑字幕](captions.srt) · [旁白和入点](lines.txt) · [质检](QA.md)

54 秒独立科普，待审。以同一声合成鼓响开头和收尾。三维模型、材质、机位和运动由代码生成，普通话用离线语音模型合成。没有实拍、录制的歌曲、真人或用户素材。

## 分镜

| 时间 | 画面 | 讲解 |
| --- | --- | --- |
| 0–6.6 秒 | 手机播放器和悬空的耳机。切到出音口，鼓响一次。 | 线不见了，歌怎么过去的？ |
| 6.6–10.5 秒 | 橙色声波在半路被划掉。 | 手机扬声器无需先把音乐放给耳机听。 |
| 10.5–17.6 秒 | 音频经编码后变成一组小数据包。 | 蓝牙音频通常经过编码、压缩和分包。 |
| 17.6–25.45 秒 | 蓝色波纹横跨两台设备，数据与变化的波形并列。 | 蓝牙在 2.4 GHz 频段用无线电波传递数据。 |
| 25.45–33.9 秒 | 从耳机推进到电路板，数据解码形成音频。 | 天线接收，接收电路和芯片恢复数据、解码。 |
| 33.9–41.7 秒 | 耳机旋转后分解，显露磁路、铜线圈和振膜。 | 数字音频还需要转换为驱动扬声器的电信号。 |
| 41.7–49 秒 | 线圈与振膜同向运动，出音端出现橙色波纹。 | 电流变化使线圈在磁场中受力，带动振膜引起空气压力变化。 |
| 49–54 秒 | 回到开头的手机和耳机，再次响起同一声鼓。 | 鼓声由耳机在耳边重新产生。 |

### 示意范围

数据包数字、波形、频率、天线位置及传输速度均为示意。蓝色波形未按真实射频时标绘制。动画省略缓冲、误码处理、数模转换和功放细节。振膜位移已放大，振动已放慢。动圈仅为一种常见结构。

- [Bluetooth SIG 技术概览](https://www.bluetooth.com/learn-about-Bluetooth/tech-overview/)
- [Bluetooth SIG 蓝牙低功耗技术介绍与音频编码](https://www.bluetooth.com/bluetooth-le-primer/)
- [耳机驱动单元比较与动圈结构](https://headphones.com/blogs/features/headphone-driver-types-explained)

## 复现

Linux、G++ 与 OpenMP、FFmpeg 和 ffprobe、Python 3、Pillow、NumPy、SciPy、sherpa-onnx 与 sherpa-onnx-core 2.0.4、Noto Sans CJK Bold。播放检查需要 Playwright 和 Chromium。

1. 在本目录建 `build`。把 [离线 Kokoro 模型](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2) 解压到其中并保留文件夹名。字体和模型均未随仓库再分发。
2. 执行 `python voice.py && python mix.py`。可编辑 lines.txt、mix.py 修改旁白和音效。
3. 执行 `bash raw.sh`。radio.cpp 的 scene 函数控制各镜头，生成 1350 × 2400 采样的画面，缩至 1080 × 1920。
4. 执行 `bash encode.sh` 生成本地高码率审片母版 master.mp4、公开高清版 final.mp4、轻量版 lite.mp4、封面和字幕。更改字幕或封面可编辑 titles.py。
5. 执行 `python check.py final.mp4 && python check.py lite.mp4 && python ../../tools/play.py final.mp4 54`。不同的编码器、CPU 和语音模型版本可能改变输出哈希。


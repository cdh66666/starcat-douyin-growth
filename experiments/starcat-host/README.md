# 星猫工作室 · 主持人动作试验 01

[5.30 秒审片](starcat-host-test.mp4) · [原画](identity.png) · [角色卡](starcat-host-guide.pdf) · [关键帧](starcat-host-frames.jpg) · [回读数据](starcat-host-qa.json)

0–1.70 秒，原创成年虚拟主持人看向镜头、浅笑、眨眼再低头。1.70–5.30 秒，视线切到呼应发饰的星形键，镜头从上方移至弹簧侧面。按键下行、灯环亮起、回位。仅含本项目合成的触点、弹簧和按键声。独立技术试验，未发布。亮灯和自由键程为概念演示，未展示施力者或完整可制造电路。

## 人物连续性

以 identity.png 为唯一人物来源。保持暖棕眼、左画面空心星夹和小星耳饰、半束发、米白衫、灰绿围裙及工作室暖逆光。闭唇动作，保留皮肤纹理。原题清单优先。《星猫一分钟》55–65 秒，以生活现象和可视原理为核心。《星猫造物局 · 实用 DIY》15–25 秒，失败与解决同机位。引导人物在切向机构后退出，结尾反应仅按需加入。参照 [制作规范](../../STYLE.md)。

## 离线复现

从本目录运行。Linux / Python 3.12，PyTorch 2.6.0 CPU，Pillow、NumPy、SciPy、PyYAML、FFmpeg，Blender 4.3.2。角色卡另需 PyMuPDF、fontTools 和 Noto Sans CJK。所有模型仅在本地推理，无人物上传。仅提交原创资产、项目代码和许可说明，依赖单独下载。

1. 取 [LivePortrait 指定代码版本](https://github.com/KlingTeam/LivePortrait/tree/9b294b3d0536135442ea73cb01e6cb3ca7029dd3) 中的 src/modules、src/config/models.yaml、src/utils/camera.py，置于 LivePortrait-main/ 对应位置。沿用其键点及表情系数约定，见 [许可](LICENSE-LivePortrait.txt)。
2. 仅下载 [官方基础模型](https://huggingface.co/KlingTeam/LivePortrait/tree/82a4fa6735ca58432b6ce39301b4b9ee066dea47/liveportrait/base_models) 的四个 .pth 文件到 weights/。手动固定裁框，未用 InsightFace、额外人脸检测器、真人驱动视频或声音。
3. 解压 [Open Image Denoise 2.3.3](https://github.com/RenderKit/oidn/releases/tag/v2.3.3) Linux x86-64 至 oidn-2.3.3.x86_64.linux/。使用新的构建目录，避免旧帧缓存。主机支持 AVX512 BF16，无 GPU。

```bash
set -e
OMP_WAIT_POLICY=passive python -u drive_host.py >drive.log
python surface.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P switch.py
python -u clean.py >clean.log
python play.py
python check.py
python guide.py
```

## 检查范围

- 34 帧逐帧三维特征体驱动及神经网络解码，原生 512 方形输出取中心 288 × 512，微纹理使用体变形场的深度采样，排除眼口及星饰区域。发丝随头部运动，没有单根动力学。快速运动时发夹、睫毛仍会变软。未验证对白、手指接触、大角度侧脸或长镜头身份稳定性。
- 72 帧 Blender Cycles 432 × 768，AgX，6 样本上限，CPU 降噪。复用本项目的[网格、灯光与相机函数](../remote-proof/model.py)。弹簧螺距和触点轴向间距按建模单位计算，未进行整机碰撞仿真。
- 输出 540 × 960、20 fps、H.264 / AAC。验收包含全片解码、眨眼差分、亮灭次序、音量峰值、关键帧和校验和。各工序并行，计时不能相加估算总用时。

回读 106 帧，目检全部 34 张人像缩略图及 12 个关键画面。第 16 帧眼睑闭合，第 61 帧按到底后亮灯，第 82 帧开始回弹并熄灯。触点间距的浮点残差绝对值小于 10⁻¹⁵，按零处理。近景的星饰已排除二次纹理叠加，低头时眼睫仍略软。此版仅验动作和剪辑。

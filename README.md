# 星猫的工位发明｜短片工程

## 三条短片 v2 · 待审

三条各 16 秒，均为原创三维概念动画。字幕、拟音、封面、镜头来源和本地验收记录随版本保存。没有实机测量结果。

| 封面 | 成片与文案 | 画面 |
|---|---|---|
| <img src="review/20261230_02_逃跑闹钟/cover.jpg" width="134" alt="贪睡键只给按一次，第二次它跑了"> | [贪睡键只给按一次，第二次它跑了](https://github.com/cdh66666/starcat-douyin-growth/raw/refs/heads/main/review/20261230_02_%E9%80%83%E8%B7%91%E9%97%B9%E9%92%9F/final.mp4)<br>[文案](review/20261230_02_逃跑闹钟/caption.md) · [来源](review/20261230_02_逃跑闹钟/provenance.md) · [检查](review/20261230_02_逃跑闹钟/qa.md) | 手按下贪睡键。五分钟后闹钟跑到拖鞋边，等主人穿好鞋才按得着。 |
| <img src="review/20261230_03_不倒咖啡/cover.jpg" width="134" alt="托盘一样歪，哪杯咖啡会洒？"> | [托盘一样歪，哪杯咖啡会洒？](https://github.com/cdh66666/starcat-douyin-growth/raw/refs/heads/main/review/20261230_03_%E4%B8%8D%E5%80%92%E5%92%96%E5%95%A1/final.mp4)<br>[文案](review/20261230_03_不倒咖啡/caption.md) · [来源](review/20261230_03_不倒咖啡/provenance.md) · [检查](review/20261230_03_不倒咖啡/qa.md) | 第 12 秒上下同框，同机位对照固定杯座和悬挂杯托。只演示倾斜。 |
| <img src="review/20261230_04_沙发夹爪/cover.jpg" width="134" alt="耳机掉进沙发缝，手短了这么一截"> | [耳机掉进沙发缝，手短了这么一截](https://github.com/cdh66666/starcat-douyin-growth/raw/refs/heads/main/review/20261230_04_%E6%B2%99%E5%8F%91%E5%A4%B9%E7%88%AA/final.mp4)<br>[文案](review/20261230_04_沙发夹爪/caption.md) · [来源](review/20261230_04_沙发夹爪/provenance.md) · [检查](review/20261230_04_沙发夹爪/qa.md) | 手指够不到，软爪从两侧降到耳机下方再收拢，送回空槽。 |


## 上一条试片

前三颗拧紧了，第四颗却顶在孔边。看侧边推杆怎样把活动螺母送到螺丝正下方。

[观看或下载 17 秒试片](https://github.com/cdh66666/starcat-douyin-growth/raw/refs/heads/main/review/20261230_01_%E7%AC%AC%E5%9B%9B%E9%A2%97/final.mp4) · [竖版封面](review/20261230_01_第四颗/cover.jpg) · [标题与文案](review/20261230_01_第四颗/caption.md) · [来源](review/20261230_01_第四颗/provenance.md) · [验收记录](review/20261230_01_第四颗/qa.md)

<img src="review/20261230_01_第四颗/cover.jpg" width="270" alt="猫耳电批遇到第四颗螺丝卡住">

当前为 AI 辅助原创 3D 概念演示，待审核。所有动作按场景时间编排。电批没有实体样机或测量数据。仓库没有账号登录、发布、评论发送、私信、付费生成或客户数据采集功能。

## 本地运行

可直接播放成片。要重新制作，请使用独立工作副本，以下命令会重写该副本内的同名渲染结果。复现环境为 Linux、G++ 及 OpenMP、Embree 4（头文件和 libembree4.so.4）、FFmpeg 含 x264、Noto Sans CJK Bold 字体集合、Python 3.12。Python 依赖列在 requirements.txt。可用 CPPFLAGS 指定 Embree 头文件上级目录，用 FONT 指定字体集合路径。测试播放需要 Chromium。

```sh
python3 -m pip install -r requirements.txt

# 新片可单独选择 clock、cup 或 bud
id=clock
bash tools/shorts/render.sh "$id"
bash tools/shorts/finish.sh "$id"
bash tools/shorts/verify.sh "$id"

# 第四颗
bash tools/render.sh
bash tools/finish.sh
python3 tools/check.py
python3 tools/play.py
```

- 新片每条 384 帧，使用独立模型、动作及机位。仅检查已下载的成片可直接运行 verify.sh。所有命令从项目根目录执行。
- 上一条的 render.sh 编译 scene.cpp，生成 408 帧 1080×1920 RGB 中间视频。预留约 1 GB 临时空间。
- finish.sh 调用同一渲染器输出独立封面机位，再合成机械拟音和字幕，导出 H.264/AAC。字体、编译器和编码器版本可能影响输出哈希。
- check.py 通过 FFmpeg 解码、检查帧数、暗帧、封面和响度，生成 build/contact.png。play.py 通过仅本机可访问的临时服务播放单一 MP4，并输出时长、尺寸、音频解码字节数、总帧、掉帧。两项测试也能直接对仓库里的成片运行。
- 重新渲染后按 [验收标准](ACCEPTANCE.md) 复查，运行 `python3 tools/manifest.py` 更新 [清单](manifest.json)，重新提交审核。详见 [待办](BACKLOG.md) 和 [协作约定](AGENTS.md)。

## 数据边界

ops 里只放空表。需要分析时把模板复制到项目之外的受限位置。按真实平台数据记录，缺失留空。不得把实际记录、订单、真实用户标识或交接原件写进仓库。

## 许可

代码、模型与视频的再使用许可待作者确定。第三方工具和字体各自适用原许可，仓库未打包这些依赖。

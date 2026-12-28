# Calamity Fortune · BGA Studio

用 Python、ModernGL 和 GLSL 重绘《東方音弾遊戯5》中的 **Calamity Fortune**。这个非官方工程提供 31 段可编辑镜头、运动轨迹、着色器和独立的 AAC 音轨。可以逐帧查看星轨、翻转方卡与双层法阵，修改文字和粒子参数，导出单帧或 4K 60 fps 全片。

**画面共 8,104 帧，约 135.067 秒。含强闪光、快速旋转与频繁切镜。**

## 快速开始

在 Windows 10 或 11 上准备带 Tk 的 Python 3.12、支持 OpenGL 4.3 的显卡和可从 PATH 调用的 FFmpeg。文字使用 Windows 本机的 Arial Black、Arial Bold 和 Times New Roman。字体文件名见 [material.py](material.py)。

在 PowerShell 中运行

~~~powershell
git clone https://github.com/SAGUMEDREAM/calamity-fortune-bga.git
cd calamity-fortune-bga
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe editor.py --test
.\.venv\Scripts\python.exe editor.py
~~~

以后可直接双击 **Open Studio.cmd**。初始画面为苍蓝星阵。若只想验证渲染和音频，可以先用下方第一条命令导出一秒钟的翻卡片段。

### 命令行渲染

在仓库根目录执行。帧号从 0 开始，起点包含在内，终点不包含在内。渲染器会覆盖同名输出文件。

~~~powershell
# 1 秒画面与声音，H.264 软件编码
.\.venv\Scripts\python.exe render.py --height 720 --codec libx264 --start 4760 --end 4820 --out test.mp4

# 4K60 全片，HEVC Main 10，需支持该格式的 NVIDIA NVENC
.\.venv\Scripts\python.exe render.py --height 2160 --codec hevc_nvenc --cq 15 --out master.mp4

# 1080p60 全片，H.264 软件编码，画面绘制仍需 OpenGL
.\.venv\Scripts\python.exe render.py --height 1080 --codec libx264 --cq 15 --out fullhd.mp4

# 在闪光中心连续导出三帧 4K PNG
.\.venv\Scripts\python.exe render.py --height 2160 --frames 4395 4396 4397 --out stills
~~~

根目录的 **calamity.m4a** 包含一条 44.1 kHz 立体声 AAC 音轨。完整导出时直接封装音频包，保留约 135.302 秒的尾音。分段截取可能有毫秒级差异。加上 `--silent` 可静音导出。工程不依赖原视频，仓库不包含原视频、成片、对照片、字体或渲染缓存。

## 操作与编辑

- 空格播放或暂停，左右键逐帧。可点时间轴、选择镜头或输入 0 至 8103 之间的帧号。实时预览在算力不足时可能跳过显示帧，离线渲染会计算每一帧。
- 预览默认静音。点击「静音」开启声音，FFmpeg 会解码临时 WAV，关闭编辑器时清理。预览开关不影响导出音轨。
- 右侧可调辉光、图形亮度、角度、半径、粒子亮度、大小、分布与 RGB 增益。单个参数只影响使用它的图层。
- 在第 3466 至 4531 帧点击「改词」，可编辑 51 条德文片段。其他时刻点击会先定位到文字段。每行按可见空间截取字母。
- 「保存参数」写入 [look.json](look.json) 和已修改的 [words.csv](words.csv)。「重置本段」只重置滑杆。导出前会自动保存。
- 「导出单帧」生成 3840 × 2160 PNG。「导出本段」和「导出全片」使用 HEVC NVENC，日志写入 export.log。其他显卡可用命令行选择 libx264。

## Glauben 转盘和分拍

- 音轨的主拍为 200 BPM。每拍 0.3 秒，对应 18 个输出帧。保留原片提前起转和错开的缩放，没有将每次画面变化吸附到最近的鼓点。
- `tracks/glauben.csv` 逐行保存原片时间、中心相对画面中央的水平与垂直偏移、圆弧半径、刻度顺时针角度、径向双影幅度、旋转曝光角、纵横比和相机滚转角。位置用 1920 × 1080 坐标，角度用度。四根刻度每隔 90° 对称，连续顺转时请保持角度递增。跨镜头分开插值。
- `faith.py` 中的 `TURN_BEATS` 标记三次出场内的 14 个起转时间，`ARROWS` 标记箭头转向。转盘角度和半径由数值轨迹控制。第 1148 个原片帧对应重绘第 2296 帧，2297 帧是两次测量之间的独立绘制。
- `sprite.frag` 在盘面内分别计算圆弧、刻度、字样和运动曝光，再将整个盘面按相机视角投影。星点由固定种子生成。此段快速横移时的遮挡、拖影和字形仍有近似。

## 星阵、蜂巢、标题和火花

| 原片帧 | 输出帧 | 可编辑参数 |
| --- | --- | --- |
| 3162 | 6324 | `camera.py` 的盘面投影与连续转角，`orrery.glsl` 的内外圈、六边形、网格与顶盘，`emission.py` 的前景光点 |
| 2741 | 5482 | `accents.py` 的 A 至 D 蜂巢组、各格入场时刻和条纹淡出，`sprite.frag` 的第 21 类图形 |
| 3016 | 6032 | `tracks/medallion.csv` 的原片帧、圆心横纵坐标、半径、角度，`accents.py` 的彩虹圈出现时刻 |
| 1800 | 3600 | `emission.py` 的亮芯、拖尾、火星和端部发光，`ribbon.py` 的两条文字基线 |

蜂巢以 1280 × 720 为坐标系，每行依次为帧号、旋转角和三组格心横纵坐标与外接圆半径。彩虹圆盘采用 960 × 540 坐标。两者均以度为角度单位。控制点之间按有界三次曲线求值。

`tracks/embers.npz` 与 `tracks/motes.npz` 为光轨和光点的数值轨迹。每行开头依次为原片帧、标识、横纵坐标、弧度方向、宽度或半径、强度。光轨另存亮芯强度，光点另存颜色和长宽比。坐标按 640 × 360 记录。渲染时依据几何和固定种子生成粒子，不需要原视频。`tracks/baseline.npz` 为镜像文字两侧的纵向偏移与可见度采样，文字仍可在 `words.csv` 中编辑。

遮挡期间的运动、部分文字、散射粒子、云层和星阵细纹是近似重建。30 fps 原片没有提供额外的半帧信息。

火花在高亮区域可能失去红色。工程用 `tracks/glints.npz` 中的短线段方向、宽度和强闪中心补齐这些位置。

## 运动修订版

| 时间 | 动画处理 |
| --- | --- |
| 00:03–00:10 | 切点两侧独立采样，开场网格和连杆沿连续角度运动 |
| 00:12–00:35 | 星形与线段跨帧关联，粒子随机种子跟随轨迹编号 |
| 00:44–00:47 | 星环按四重旋转对称性收束，螺旋与高光共用运动曲线 |
| 00:57–01:15 | 每块字卡保持朝向、行数和裁切侧，六次强光分别沿连续路径移动 |
| 01:17–01:21 | 方卡共用旋转坐标系，平移与转速决定方向拖影 |
| 01:31–01:34 | 蜂巢从中心展开，中央十字收拢后再出现笑脸 |
| 01:41–02:01 | 法阵镜头采用分段三次曲线，画面纵向卷动经过整数周期 |

## 工程结构

| 文件 | 用途 |
| --- | --- |
| [editor.py](editor.py)、[preview_audio.py](preview_audio.py) | Tk 预览、镜头选择、参数面板、声音和导出 |
| [settings.py](settings.py)、[timeline.py](timeline.py) | 分段边界、参数和德文时间标记 |
| [animation.py](animation.py)、[geometry.py](geometry.py) | 逐镜编排、图形、粒子、曲线连接与曝光控制 |
| [camera.py](camera.py) | VIEWS 控制法阵中心、半径、倾角、旋转与光源，方卡运动见 [deck.py](deck.py) 与 [incline.py](incline.py) |
| [motion.py](motion.py) | 关联运动对象并生成连续轨迹 |
| [world.glsl](world.glsl)、[orrery.glsl](orrery.glsl) | 网格、舞台、光束、星云和投影法阵 |
| [sprite.vert](sprite.vert)、[sprite.frag](sprite.frag)、[material.py](material.py) | 实例化图形、文字和字体图集 |
| [common.glsl](common.glsl)、[finish.glsl](finish.glsl) | 绘制函数、辉光、失焦、拖影和调色 |
| [render.py](render.py) | OpenGL 合成、FFmpeg 编码与音视频封装 |

轨迹保存在 [tracks](tracks)。坐标原点在画面中心，向右为正 X，向下为正 Y，距离以画面高度为单位。编辑器、look.json 与 words.csv 使用 60 Hz 输出帧号。原片 30 Hz 的第 f 帧对应输出第 2f 帧。

- stars.npz、paths.npz、type.npz 和 cards.npz 的 keys 表首列是 30 Hz 时间刻度，分别记录星形、线段、文字区域和方卡的观测值。方卡现由 deck.py 和 incline.py 编排，cards.npz 保留测量记录。
- motion.npz 已随工程提供。stars、letters 和 paths 表的前三列是 60 Hz 帧号、对象编号和不透明度。head 表按 30 Hz 保存光点位置与可见度。
- light.csv 记录曝光、背景色与光心，intro.csv 和 circle.csv 保存开场和彩环测量值。

修改 stars.npz、paths.npz 或 type.npz 后，在仓库根目录运行 `.\.venv\Scripts\python.exe motion.py` 重新生成 motion.npz，然后重启编辑器。修改文字、滑杆或相机参数无需重新生成轨迹。

4K 与 1080p 均在目标尺寸的帧缓冲中独立绘制。FFmpeg 接收同尺寸的 RGBA，进行 BT.709 色彩转换和编码。HEVC Main 10 指输出编码格式，送入编码器的 RGB 为每通道 8 位。原片提供构图、曝光和运动的测量依据，渲染器不读取原片画面。中间时刻由几何、粒子和运动曲线重新计算。

高速德文中有被遮挡的字母，部分片段为估写。粒子位置、字体、法阵透视和闪切时序与参考作品仍有差异。

## 署名与许可

参考作品为《【東方音弾遊戯5】LeaF - Calamity Fortune》。原片署名为 Remix **LeaF**，Movie **Optie**。

本仓库的程序代码和着色器按 [MIT License](LICENSE) 发布。该许可不涵盖原作、音乐、录音和第三方字体。基底音频 `calamity.m4a` 单独随工程提供，相关权利归各自权利人所有。

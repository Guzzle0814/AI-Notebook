# 雾汀 · Cloudfall

云岭观测站 07 是一处悬在峡谷上的避风舱。午睡的人、架在崖口的躺椅和远处的水面都用网格建成。玩家是另一位背包旅人。参考画面之外延展了观测舱、遮阳露台、台阶和观景台。悬崖与湖谷用于远眺，无法步行到湖底。

[打开图文导览](导览.html)　·　[26 秒走览](Cloudfall.mp4)　·　[Blender 原尺寸渲染](Cloudfall.png)　·　[Unity 相机画面](Preview/Outlook.png)

## 观测台

[16 秒风景短片](Scenery.mp4)　·　[观测桌](Preview/Field0.png)　·　[飞瀑](Preview/Field1.png)　·　[湖心石拱](Preview/Field3.png)　·　[木廊月色](Preview/Moonlight.png)

按 **G** 或走到观测桌旁按 **E**。用 **A / D** 或数字 **1 到 8** 切换角度，按住左键转动镜头，滚轮变焦，右键复位。空格启动或暂停慢摇，**T** 切换光照。按 **G**、**E** 或 **Esc** 回到原位。人物镜头与观测镜头可直接用 **P** 与 **G** 互切。

| 按键 | 风景 | 按键 | 风景 |
| --- | --- | --- | --- |
| 1 | 观测桌 | 5 | 风铃木廊 |
| 2 | 飞瀑 | 6 | 值班室 |
| 3 | 石门远眺 | 7 | 短波电台 |
| 4 | 湖心石拱 | 8 | 回望观测站 |

观测桌的等高线、数值和曲线是为这座虚构观测站绘制的仪表。第 4 号相机位于远景水面上方，角色会留在站内。图文导览提供八组新旧场景拖动对照。

## 面部对照

[正面](Preview/Straight.png)　·　[斜面](Preview/Oblique.png)　·　[侧面](Preview/Silhouette.png)　·　[实机近景](Preview/UnityOblique.png)

在导览的「面部」一节切换角度，拖动滑块对比 v6 和 v7。进入游戏后先按 **P**，再按 **6** 看正面、**7** 看斜面、**8** 看侧面。用 **T** 切换光线，观察闭眼时的眼睑、鼻梁与下唇的阴影。

## 午睡的旅人

[人物近景](Preview/Portrait.png)　·　[16 秒人物短片](Portrait.mp4)　·　[独立人物模型](Traveller.blend)　·　[透明背景全身图](Preview/Traveller.png)

在全景或步行时按 **P** 就能看人物。**A / D** 或数字 **1 到 8** 切换机位，按住鼠标左键拖动环绕，滚轮变焦，右键复位。**空格** 控制缓慢环绕，**T** 换光，**F1** 隐藏界面。再按 **P** 返回之前的位置。近景中暂停行走，人物呼吸、发梢和环境仍在运动。

**Traveller.blend** 单独收录这一位午睡者。打开后按数字键盘 **0** 退出相机，按住中键旋转查看。大纲视图的 **00** 可整体移动，**01** 与 **02** 分别整理头部和身体。25 个网格按部位与材质拆分，9 台相机、3 盏灯。按 **F12** 渲染透明底全身图。模型按卧姿塑形，没有绑定行走骨骼。可操控的背包旅人保留在场景中。

## 先走一遍

打开 `Windows/Cloudfall.exe`。如果使用 [Windows 压缩包](Cloudfall-Win64.zip)，先解压整个文件夹。无需启动编辑器。

1. 首屏是参考图的 3∶1 全景。按 **Enter** 或单击进入第一人称，鼠标环视，**WASD** 行走，**Shift** 快走。
2. 沿右手边的木地板，从条纹遮阳篷旁走下八级台阶，在双筒观测镜旁按 **E**，滚轮变焦，按 **E** 返回。
3. 上楼回舱，找到挂有地图与圆钟的工作台。在双表盘收音机旁按 **E** 收听或关闭电台。
4. 按 **V** 查看背包旅人，**T** 依次切换晨光、正午、落日和蓝调时刻，**Tab** 回看原构图。再次按 **Tab** 回到之前站位。

| 按键 | 动作 |
| --- | --- |
| 按住鼠标右键 | 行走时放大观察 |
| R | 返回出发点 |
| M | 切换游戏静音 |
| H、F1、F2 | 帮助、隐藏界面、切换实时倒影 |
| Esc | 收起帮助、离开镜筒或释放鼠标。单击继续 |
| Q | 鼠标释放后退出独立版 |

## 文件与修改

- **Cloudfall.blend** 在 Blender 4.5.18 LTS 创建。默认相机是原图构图，F12 渲染。另有 3 台场景检查相机、8 台观测相机和 10 台人物相机。灯光包括太阳和局部灯，材质使用名为 Pigment 的顶点颜色、程序纹理和距离雾。Guide 集合是玩家身体部件，默认在 Blender 中隐藏，Unity 负责组装和驱动。
- **Explore** 是 Unity 6000.7.0f1 的独立项目。用 Unity Hub 添加此目录，在项目中打开 `Assets/Cloudfall.unity` 再按 Play。Unity 实时材质与 Cycles 离线材质分别实现，色调、雾和阴影会有差异。倒影是实时平面反射，关闭可降低负载。
- **Source** 中的 `watershed.py` 负责湖心石拱、岸线、飞瀑和林地，`observatory.py` 负责测绘桌和站内器材。文件夹包含建模、音效和影片生成源码。**Explore/Assets** 还包括 C#、着色器、14 个 WAV 源文件和网格资产。Blender 与 Unity 都可以离线打开现有资产。首次导入精简的 Unity 工程可能需要本机包缓存或网络。
- **Cloudfall.mp4** 由独立版相机沿脚本路线采集，30 帧每秒，共 26 秒。配音轨使用相同的环境素材和按实际步点排布的脚步。视频不显示操作界面。
- [测试与恢复记录](PROGRESS.md) 列出本机实测和适用边界。项目文件可从 [精简工程包](Cloudfall-Source.zip) 恢复。

## 继续开发

这些命令用于开发副本。现有成品无需执行。新建副本后再生成，避免覆盖在 Blender 或 Unity 中手工编辑的部分。模型通过网格数据流与布局文件一次性导入，手动修改已保存的 .blend 不会自动同步回 Unity。

1. 运行 Blender 便携版，使用参数 `-b --factory-startup --python-exit-code 1 --python Source/cloudfall.py -- export`。主脚本会生成 .blend、`Explore/Assets/Editor/Cloud.meshdata` 和 `CloudLayout.json`。换为 `-- full 3600 40 cover` 会同时渲染。若本机遇到启动不稳定，可把该次 Blender 进程限制在已验证稳定的逻辑核心上，本轮未改变全局系统设置。
2. 声音源已打包。单独导出人物用 Blender 运行同目录的 `Source/character.py`，需要先生成主场景文件。若要从头合成，用带 NumPy 的 Python 运行 `Source/soundscape.py`。
3. 关闭副本的 Unity 编辑器。给 Unity.exe 传入 `-batchmode -quit -projectPath "<副本中的 Explore 绝对路径>" -executeMethod StationBuilder.Construct -logFile "<独立日志路径>"`。这会重建场景与导入资产。改用 `StationBuilder.Sample` 可以只检查当前场景，改用 `StationBuilder.Player` 可以生成 Windows 程序。用相同版本编辑器并保留 D3D 图形设备。
4. 传入独立版测试参数 `-cloudTest -frames "<新建的测试目录>" -logFile "<独立日志路径>"` 可运行回归检查并导出相机图像，附加 `-bench` 做渲染读回测试。附加 `-tour` 采集 780 张走览图和脚步时间表，单独附加 `-album` 采集 480 张人物镜头，或单独附加 `-landscape` 采集 480 张风景镜头。传入 Blender 参数 `-b --factory-startup --python Source/film.py -- "<采集目录>" "<新文件.mp4>"` 即可合成走览视频。

本轮只在这台 Windows 电脑上验证。开场中文界面使用系统字体。自动检查调用了游戏的运动、观察与音频路径，未逐键进行人工操作，也没有在其他显卡上验证。

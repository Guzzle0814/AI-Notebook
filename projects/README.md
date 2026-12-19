# 工程档案

两个主要项目均保留了当前工程和配套的 Windows 运行目录。即使原来的聊天和制作目录找不到了，也可以从本库查看这些文件。调试时请先复制出一份工作副本，以免覆盖存档。

## 01　第一人称酒馆 · EmberInn

![走进酒馆](3d/outputs/Entry.png)

- **回看**　[全景](3d/outputs/Unity.png) · [吧台](3d/outputs/Bar.png) · [用餐区](3d/outputs/Seats.png) · [壁炉](3d/outputs/Hearth.png)
- **试玩**　进入 `projects/3d/outputs/Windows`，双击 [EmberInn.exe](3d/outputs/Windows/EmberInn.exe)。保留整个文件夹。单击或回车进入，WASD 移动，鼠标环视，左 Shift 快走，R 复位，Esc 释放鼠标后按 Q 退出。
- **接着编辑**　用 Unity 6000.7.0f1 打开 [EmberInn 目录](3d/outputs/EmberInn/)。初版布景在 [EmberInn.unity](3d/outputs/EmberInn/Assets/EmberInn.unity)，后来能走动的版本在 [Walk/AfterHours.unity](3d/outputs/EmberInn/Assets/Walk/AfterHours.unity)。
- **建模资料**　保留 [OBJ](3d/outputs/EmberInn.obj)、[材质](3d/outputs/EmberInn.mtl)、[初版 Blender 脚本](3d/outputs/BuildInn.py)、[后期场景数据源](3d/outputs/EmberInn/Assets/Walk/Editor/Design.js.txt)及两份早期生成脚本。酒馆原目录没有现成的 .blend 文件，晚期可玩场景以 Unity 工程为准。

## 02　雾汀 · Cloudfall

![湖谷的日光](3d/outputs/Cloudfall/Preview/Scene8Welcome.png)

- **回看**　[八版图文导览](3d/outputs/Cloudfall/导览.html) · [26 秒走览](3d/outputs/Cloudfall/Cloudfall.mp4) · [16 秒人物](3d/outputs/Cloudfall/Portrait.mp4) · [16 秒风景](3d/outputs/Cloudfall/Scenery.mp4)。视频带声音，按需播放。
- **试玩**　进入 `projects/3d/outputs/Cloudfall/Windows`，双击 [Cloudfall.exe](3d/outputs/Cloudfall/Windows/Cloudfall.exe)。也可以解压[原 Windows 包](3d/outputs/Cloudfall/Cloudfall-Win64.zip)。回车进入，WASD 移动，M 切静音，T 切光照，G 看风景，P 看人物。详见[操作说明](3d/outputs/Cloudfall/README.md)。
- **接着编辑**　Unity 6000.7.0f1 打开 [Explore 目录](3d/outputs/Cloudfall/Explore/)，选择 [Assets/Cloudfall.unity](3d/outputs/Cloudfall/Explore/Assets/Cloudfall.unity)。Blender 4.5.18 LTS 使用[场景](3d/outputs/Cloudfall/Cloudfall.blend)和[独立人物](3d/outputs/Cloudfall/Traveller.blend)。还有[制作脚本](3d/outputs/Cloudfall/Source/)。
- **版本与验证**　[制作记录](3d/outputs/Cloudfall/PROGRESS.md) · [实测记录](3d/outputs/Cloudfall/Validation.txt) · [原精简工程包](3d/outputs/Cloudfall/Cloudfall-Source.zip)。原包的 626 项均与对应原件一致。本库展开版另含 PackageManagerSettings.asset 和 UIToolkitProjectSettings.asset，保存在 Explore/ProjectSettings 中。

## 附录　从像素酒馆走来

[五个早期工程的源码包](early/Unity-sources.zip)包括 PixelProbe、Ember、Ember2、Hearth 和 Lantern 的核心 Unity 目录、可用说明与生成记录。它保存的是归档当时的文件状态，不含原仓库的全部 Git 历史。解压后把想看的子目录作为单独 Unity 项目打开。

[Ember](early/Ember.png) · [Ember2](early/Ember2.png) · [晴溪镇](early/Hearth.png) · [暮灯酒馆](early/hall.png) · [夜景](early/night.png) · [小镇](early/town.png) · [暮灯酒馆 Windows 试玩包](early/LanternInn-Windows.zip)

## 附录　像素试画和早期设计

[58 张原图与参数](pixel-lab.md) · [早期设计](early/Design.md) · [进度原稿](early/Progress.md.txt) · [收尾复盘](early/Review.md.txt) · [暮灯酒馆说明](early/Lantern.md.txt)

试画册收录 18 张底模对照、20 张训练样本、4 张雪景、2 张人物、2 张重绘输入和 12 张重绘结果。四份游戏生成记录另有单独入口。自训权重独立备份，第三方模型不在里面。原始记录按当时的目录书写，纯文本里的相对路径只作出处。

## 保留了什么

- 保留源资产、程序、Unity 的 Assets、Packages 与 ProjectSettings，包括资源 .meta 文件。保留两款独立程序运行所需的文件和原有展示材料。排除了 Library、Logs、UserSettings、安装器和工具缓存。首次打开工程可能需要本机包缓存或联网获取依赖。
- [源档校验清单](SHA256SUMS)按仓库根目录记录相对路径。需要检查时使用[校验工具](../.agents/skills/ai-notebook/scripts/check_archive.py)。原始记录中的快照编号指向旧机器上的开发记录；本仓库可以直接恢复选定版本，没有收录全部中间工程。
- 仓库只在本地保存。运行文件、素材和文档均按私人归档处理，对外分享前另核对内容与许可。

[我们怎么做出这两个场景的](../journal/2026-12-3d.md) · [返回首页](../README.md)

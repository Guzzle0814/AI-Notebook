# 像素试画册 · 58 张原图与参数

2026 年 12 月 18 日 · 这些图是当时的生成结果。想知道为什么做这些对照，先读[那扇门，怎么到了夜里就成了壁炉](../journal/2026-12-pixel-lab.md)。

每张图下面都能打开同名 JSON。先看画面，再查底模、权重、种子、提示词和尺寸。记录的字段随实验变化。在浏览器里点击图片可放大，按 Esc 返回。

## 进入暮灯酒馆的四条记录

四条均为 Dreamshaper PixelArt v1.0，版本号 142421。下面的图册包含选片前的对照，不能仅凭编号断言某张对照图就是最终贴图。

[Back · 后墙](pixel-lab/ArtRecords/Back.json)　[Bar · 室内](pixel-lab/ArtRecords/Bar.json)　[Market · 集市](pixel-lab/ArtRecords/Market.json)　[River · 河畔](pixel-lab/ArtRecords/River.json)　[最终实机](early/hall.png)

## 三个底模的六道题

三列依次是 All in one Pixel Model、Dreamshaper PixelArt、Fantasy World。按场景和种子横向比较。第一列多用了模型触发词，别把差别全部算在权重上。[当时的比较脚本](pixel-lab/work/ckrun.py)

### 大厅 · 814

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-0](pixel-lab/outputs/CheckpointTrial/34-0.png) | ![Dreamshaper，129879-0](pixel-lab/outputs/CheckpointTrial/129879-0.png) | ![Fantasy World，11031-0](pixel-lab/outputs/CheckpointTrial/11031-0.png) |
| [34-0 · 参数](pixel-lab/outputs/CheckpointTrial/34-0.json) | [129879-0 · 参数](pixel-lab/outputs/CheckpointTrial/129879-0.json) | [11031-0 · 参数](pixel-lab/outputs/CheckpointTrial/11031-0.json) |

### 大厅 · 4411

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-1](pixel-lab/outputs/CheckpointTrial/34-1.png) | ![Dreamshaper，129879-1](pixel-lab/outputs/CheckpointTrial/129879-1.png) | ![Fantasy World，11031-1](pixel-lab/outputs/CheckpointTrial/11031-1.png) |
| [34-1 · 参数](pixel-lab/outputs/CheckpointTrial/34-1.json) | [129879-1 · 参数](pixel-lab/outputs/CheckpointTrial/129879-1.json) | [11031-1 · 参数](pixel-lab/outputs/CheckpointTrial/11031-1.json) |

### 小镇 · 814

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-2](pixel-lab/outputs/CheckpointTrial/34-2.png) | ![Dreamshaper，129879-2](pixel-lab/outputs/CheckpointTrial/129879-2.png) | ![Fantasy World，11031-2](pixel-lab/outputs/CheckpointTrial/11031-2.png) |
| [34-2 · 参数](pixel-lab/outputs/CheckpointTrial/34-2.json) | [129879-2 · 参数](pixel-lab/outputs/CheckpointTrial/129879-2.json) | [11031-2 · 参数](pixel-lab/outputs/CheckpointTrial/11031-2.json) |

### 小镇 · 4411

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-3](pixel-lab/outputs/CheckpointTrial/34-3.png) | ![Dreamshaper，129879-3](pixel-lab/outputs/CheckpointTrial/129879-3.png) | ![Fantasy World，11031-3](pixel-lab/outputs/CheckpointTrial/11031-3.png) |
| [34-3 · 参数](pixel-lab/outputs/CheckpointTrial/34-3.json) | [129879-3 · 参数](pixel-lab/outputs/CheckpointTrial/129879-3.json) | [11031-3 · 参数](pixel-lab/outputs/CheckpointTrial/11031-3.json) |

### 街道 · 814

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-4](pixel-lab/outputs/CheckpointTrial/34-4.png) | ![Dreamshaper，129879-4](pixel-lab/outputs/CheckpointTrial/129879-4.png) | ![Fantasy World，11031-4](pixel-lab/outputs/CheckpointTrial/11031-4.png) |
| [34-4 · 参数](pixel-lab/outputs/CheckpointTrial/34-4.json) | [129879-4 · 参数](pixel-lab/outputs/CheckpointTrial/129879-4.json) | [11031-4 · 参数](pixel-lab/outputs/CheckpointTrial/11031-4.json) |

### 房间 · 2092

| All in one | Dreamshaper | Fantasy World |
| --- | --- | --- |
| ![All in one，34-5](pixel-lab/outputs/CheckpointTrial/34-5.png) | ![Dreamshaper，129879-5](pixel-lab/outputs/CheckpointTrial/129879-5.png) | ![Fantasy World，11031-5](pixel-lab/outputs/CheckpointTrial/11031-5.png) |
| [34-5 · 参数](pixel-lab/outputs/CheckpointTrial/34-5.json) | [129879-5 · 参数](pixel-lab/outputs/CheckpointTrial/129879-5.json) | [11031-5 · 参数](pixel-lab/outputs/CheckpointTrial/11031-5.json) |

## 四次看同一个雪景

种子 216，按未加载、40 步、80 步和 120 步对读。比较木道、门窗和远山。训练步数增加，画面并不一定更合适。

| 未加权重或第 80 步 | 第 40 步或 120 步 |
| --- | --- |
| ![未加权重或第 80 步，trial0-0](pixel-lab/outputs/tavern/trial0-0.png) | ![第 40 步或 120 步，trial0-40](pixel-lab/outputs/tavern/trial0-40.png) |
| [trial0-0 · 参数](pixel-lab/outputs/tavern/trial0-0.json) | [trial0-40 · 参数](pixel-lab/outputs/tavern/trial0-40.json) |
| ![未加权重或第 80 步，trial0-80](pixel-lab/outputs/tavern/trial0-80.png) | ![第 40 步或 120 步，trial0-120](pixel-lab/outputs/tavern/trial0-120.png) |
| [trial0-80 · 参数](pixel-lab/outputs/tavern/trial0-80.json) | [trial0-120 · 参数](pixel-lab/outputs/tavern/trial0-120.json) |

## 两张底图，十二次重绘

原图各一张。对照的六张都从相应的原图重新开始。看前桌、后柜台与人群，最后才看整体亮度。[图生图实验脚本](pixel-lab/work/structure_test.py)

### 参照图 play0-9

![play0-9，原始输入](pixel-lab/outputs/tavern/play0-9.png)

[原图参数](pixel-lab/outputs/tavern/play0-9.json) · 上排重绘强度 0.35，下排 0.55。每列使用一套权重配置。

| 仅底模 | 加 rw | rw 与 shift80 |
| --- | --- | --- |
| ![仅底模，lock-play0-9-35-base](pixel-lab/outputs/tavern/lock-play0-9-35-base.png) | ![加 rw，lock-play0-9-35-rw](pixel-lab/outputs/tavern/lock-play0-9-35-rw.png) | ![rw 与 shift80，lock-play0-9-35-mix](pixel-lab/outputs/tavern/lock-play0-9-35-mix.png) |
| [lock-play0-9-35-base · 参数](pixel-lab/outputs/tavern/lock-play0-9-35-base.json) | [lock-play0-9-35-rw · 参数](pixel-lab/outputs/tavern/lock-play0-9-35-rw.json) | [lock-play0-9-35-mix · 参数](pixel-lab/outputs/tavern/lock-play0-9-35-mix.json) |
| ![仅底模，lock-play0-9-55-base](pixel-lab/outputs/tavern/lock-play0-9-55-base.png) | ![加 rw，lock-play0-9-55-rw](pixel-lab/outputs/tavern/lock-play0-9-55-rw.png) | ![rw 与 shift80，lock-play0-9-55-mix](pixel-lab/outputs/tavern/lock-play0-9-55-mix.png) |
| [lock-play0-9-55-base · 参数](pixel-lab/outputs/tavern/lock-play0-9-55-base.json) | [lock-play0-9-55-rw · 参数](pixel-lab/outputs/tavern/lock-play0-9-55-rw.json) | [lock-play0-9-55-mix · 参数](pixel-lab/outputs/tavern/lock-play0-9-55-mix.json) |

### 参照图 floor3-2

![floor3-2，原始输入](pixel-lab/outputs/tavern/floor3-2.png)

[原图参数](pixel-lab/outputs/tavern/floor3-2.json) · 上排重绘强度 0.35，下排 0.55。每列使用一套权重配置。

| 仅底模 | 加 rw | rw 与 shift80 |
| --- | --- | --- |
| ![仅底模，lock-floor3-2-35-base](pixel-lab/outputs/tavern/lock-floor3-2-35-base.png) | ![加 rw，lock-floor3-2-35-rw](pixel-lab/outputs/tavern/lock-floor3-2-35-rw.png) | ![rw 与 shift80，lock-floor3-2-35-mix](pixel-lab/outputs/tavern/lock-floor3-2-35-mix.png) |
| [lock-floor3-2-35-base · 参数](pixel-lab/outputs/tavern/lock-floor3-2-35-base.json) | [lock-floor3-2-35-rw · 参数](pixel-lab/outputs/tavern/lock-floor3-2-35-rw.json) | [lock-floor3-2-35-mix · 参数](pixel-lab/outputs/tavern/lock-floor3-2-35-mix.json) |
| ![仅底模，lock-floor3-2-55-base](pixel-lab/outputs/tavern/lock-floor3-2-55-base.png) | ![加 rw，lock-floor3-2-55-rw](pixel-lab/outputs/tavern/lock-floor3-2-55-rw.png) | ![rw 与 shift80，lock-floor3-2-55-mix](pixel-lab/outputs/tavern/lock-floor3-2-55-mix.png) |
| [lock-floor3-2-55-base · 参数](pixel-lab/outputs/tavern/lock-floor3-2-55-base.json) | [lock-floor3-2-55-rw · 参数](pixel-lab/outputs/tavern/lock-floor3-2-55-rw.json) | [lock-floor3-2-55-mix · 参数](pixel-lab/outputs/tavern/lock-floor3-2-55-mix.json) |

## 两个独立人物

| 红发店员 | 白胡子铁匠 |
| --- | --- |
| ![红发店员，crew0-0](pixel-lab/outputs/tavern/crew0-0.png) | ![白胡子铁匠，crew1-0](pixel-lab/outputs/tavern/crew1-0.png) |
| [crew0-0 · 参数](pixel-lab/outputs/tavern/crew0-0.json) | [crew1-0 · 参数](pixel-lab/outputs/tavern/crew1-0.json) |

## 当时拿来训练的二十张

下列样本由本地模型生成。原始图注见[外景清单](pixel-lab/work/trainset.json)与[室内清单](pixel-lab/work/service.json)。训练方式可对照[外景脚本](pixel-lab/work/train_inn.py)和[室内脚本](pixel-lab/work/train_shift.py)。

### 外景组

| 外景样本 A | 外景样本 B |
| --- | --- |
| ![外景样本 A，A-river-retro](pixel-lab/outputs/tavern/A-river-retro.png) | ![外景样本 B，A-river-rw](pixel-lab/outputs/tavern/A-river-rw.png) |
| [A-river-retro · 参数](pixel-lab/outputs/tavern/A-river-retro.json) | [A-river-rw · 参数](pixel-lab/outputs/tavern/A-river-rw.json) |
| ![外景样本 A，B0-lamp](pixel-lab/outputs/tavern/B0-lamp.png) | ![外景样本 B，B0-retro](pixel-lab/outputs/tavern/B0-retro.png) |
| [B0-lamp · 参数](pixel-lab/outputs/tavern/B0-lamp.json) | [B0-retro · 参数](pixel-lab/outputs/tavern/B0-retro.json) |
| ![外景样本 A，B1-lamp](pixel-lab/outputs/tavern/B1-lamp.png) | ![外景样本 B，B1-retro](pixel-lab/outputs/tavern/B1-retro.png) |
| [B1-lamp · 参数](pixel-lab/outputs/tavern/B1-lamp.json) | [B1-retro · 参数](pixel-lab/outputs/tavern/B1-retro.json) |
| ![外景样本 A，B1-rw](pixel-lab/outputs/tavern/B1-rw.png) | ![外景样本 B，B1-xe](pixel-lab/outputs/tavern/B1-xe.png) |
| [B1-rw · 参数](pixel-lab/outputs/tavern/B1-rw.json) | [B1-xe · 参数](pixel-lab/outputs/tavern/B1-xe.json) |

### 室内组

| 室内样本 A | 室内样本 B |
| --- | --- |
| ![室内样本 A，hall0-02](pixel-lab/outputs/tavern/hall0-02.png) | ![室内样本 B，hall1-02](pixel-lab/outputs/tavern/hall1-02.png) |
| [hall0-02 · 参数](pixel-lab/outputs/tavern/hall0-02.json) | [hall1-02 · 参数](pixel-lab/outputs/tavern/hall1-02.json) |
| ![室内样本 A，hall0-20](pixel-lab/outputs/tavern/hall0-20.png) | ![室内样本 B，hall1-20](pixel-lab/outputs/tavern/hall1-20.png) |
| [hall0-20 · 参数](pixel-lab/outputs/tavern/hall0-20.json) | [hall1-20 · 参数](pixel-lab/outputs/tavern/hall1-20.json) |
| ![室内样本 A，hall0-22](pixel-lab/outputs/tavern/hall0-22.png) | ![室内样本 B，hall1-00](pixel-lab/outputs/tavern/hall1-00.png) |
| [hall0-22 · 参数](pixel-lab/outputs/tavern/hall0-22.json) | [hall1-00 · 参数](pixel-lab/outputs/tavern/hall1-00.json) |
| ![室内样本 A，hall1-30](pixel-lab/outputs/tavern/hall1-30.png) | ![室内样本 B，hall1-31](pixel-lab/outputs/tavern/hall1-31.png) |
| [hall1-30 · 参数](pixel-lab/outputs/tavern/hall1-30.json) | [hall1-31 · 参数](pixel-lab/outputs/tavern/hall1-31.json) |
| ![室内样本 A，hall2-00](pixel-lab/outputs/tavern/hall2-00.png) | ![室内样本 B，hall2-10](pixel-lab/outputs/tavern/hall2-10.png) |
| [hall2-00 · 参数](pixel-lab/outputs/tavern/hall2-00.json) | [hall2-10 · 参数](pixel-lab/outputs/tavern/hall2-10.json) |
| ![室内样本 A，room0-0](pixel-lab/outputs/tavern/room0-0.png) | ![室内样本 B，room0-3](pixel-lab/outputs/tavern/room0-3.png) |
| [room0-0 · 参数](pixel-lab/outputs/tavern/room0-0.json) | [room0-3 · 参数](pixel-lab/outputs/tavern/room0-3.json) |

## 怎样查到原始依据

- [52 节原研究记录](pixel-lab/Research.md.txt)保留当时的思考、待验证想法和旧路径。以纯文本存放，原文引用的部分临时图、视频和工具只在制作环境中。第 33–35 节比较后柜台，第 51–52 节回看昼夜样本。
- 本地笔记旁的 AI-Notebook-Archives 另存 PixelLab-LoRA_2026-12-18.zip，含 amber 与 shift 各三份自训权重，分别为 40、80、120 步。[六份权重校验值](pixel-lab/LoRA-SHA256SUMS)可与包内文件核对。单独带走笔记时，仍可离线看图和参数。
- 本页保存实验依据。第三方底模、其他 LoRA、模型缓存、训练环境和完整的社区选片图库未打包。脚本是原始版本，可能依赖旧电脑目录或额外组件。只读回看无需运行它们。

[回到工程档案](README.md) · [返回章节目录](../book/SUMMARY.md)

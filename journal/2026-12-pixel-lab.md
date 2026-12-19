# 那扇门，怎么到了夜里就成了壁炉

2026 年 12 月 18 日 · 像素美术实验 · 三张选片参考与本地试画，点击可放大

## 门口怎么生起了火

| 说好的白天 | 说好的夜晚 |
| --- | --- |
| ![白天，后方有门，过道有人站着](../projects/pixel-lab/outputs/tavern/hall0-02.png) | ![夜晚，后门的位置出现炉火，桌椅也变了](../projects/pixel-lab/outputs/tavern/hall1-02.png) |

两张图用了相同的种子和模型权重。想象玩家傍晚从镇上回来。他点着白天那扇门，现在那里烧着一炉火。这就是当时最难解决的地方。要让人相信时间过去了，得先让他相信这还是原来那间屋子。

## 三张图里，哪一点值得带回来

> 我觉得还是这个审美的问题。

第一次从四百多张里挑，留下了十四张。后来图库继续扩大到 2,081 张。这两个数对应不同阶段。用户又把其中三张单独发了回来。

| 微缩街区 | 月下灯笼 | 落日小屋 |
| --- | --- | --- |
| ![微缩街区，社区参考图 2831184](../projects/pixel-lab/references/2831184.jpg) | ![月下灯笼，社区参考图 28204411](../projects/pixel-lab/references/28204411.jpg) | ![落日小屋，社区参考图 26086128](../projects/pixel-lab/references/26086128.jpg) |
| [OrangePumpking](https://civitai.com/models/158081?modelVersionId=177630) | [juankerr](https://civitai.com/models/729850?modelVersionId=816149) | [koronyx](https://civitai.com/models/683579?modelVersionId=765098) |

**你选的是上面三张。** 名字与链接沿用当时选片库记录的模型发布者。三张社区预览只供私人回看，未用于这两轮训练，未核定再分发许可。下面是当时 AI 提出的解释，只适用于这次尝试。

| 用户又发来的一张 | 值得试着带进大厅的细节 | 当时打算怎么检验 |
| --- | --- | --- |
| [微缩街区 #2831184](https://civitai.com/images/2831184) | 店招、窗格、摊位挤在一起，却分得出几家店 | 瓶罐和锅具集中在后架，人走的地方留出来 |
| [月下灯笼 #28204411](https://civitai.com/images/28204411) | 大片冷蓝里有几处一眼看得见的暖窗 | 看窗、墙角和桌面的光色有没有区别 |
| [落日小屋 #26086128](https://civitai.com/images/26086128) | 暗松林里亮着一扇门，让人想走近 | 缩小到游戏大小，第一眼还能否找到出餐口 |

这些是参考图的在线出处。选片是为了表达喜好。两轮微调用的是本地自己生成的样本。后来用户拿《Travellers Rest》说明希望看到的镜头，画风依旧可以探索。见[当时说的原话](2026-12-tavern.md#我想看游戏里是什么样)。

## 底模、LoRA 和那台显卡

用户问过，为什么同样的模型在本机看起来像一幅模糊的油画。我们先把“同样”拆开。底模负责画出场景，LoRA 叠加特定方向的调整。即使两个人拿到同一个 LoRA，底模、输入图、提示词、采样、放大和筛选仍可能不同。

当时没有拿到作者的完整制作条件，也没有用一模一样的输入在本机和云端对照。单看两张成品，无法把差别归因给 4090。下一步真正能验证的是换底模后，同一份需求会得到什么。

| 同一个种子 216，不加自训 LoRA | 加上外景第 80 步权重 |
| --- | --- |
| ![雪地木屋，院门前是雪地和小路](../projects/pixel-lab/outputs/tavern/trial0-0.png) | ![木屋前出现了醒目的木道和栅栏](../projects/pixel-lab/outputs/tavern/trial0-80.png) |

这组里木道、栅栏和远山都变了。你可以喜欢右边的结果，但如果只想换一下天气，这个变化已经过头了。[不加的参数](../projects/pixel-lab/outputs/tavern/trial0-0.json) · [第 80 步参数](../projects/pixel-lab/outputs/tavern/trial0-80.json)

## 两次微调和一个遗漏

| 实验 | 用什么训练 | 希望观察什么 |
| --- | --- | --- |
| amberhaven | [8 张自生成外景和图注](../projects/pixel-lab/work/trainset.json) | 保留暮色、屋子和让人想靠近的暖光 |
| innshift | [12 张自生成室内图和图注](../projects/pixel-lab/work/service.json) | 游戏视角、吧台、桌椅、服务员和客人能不能共处 |

两轮都是 SDXL，LoRA 秩为 8，各 120 步，分别在第 40、80、120 步保存。室内组包括五张日间大厅、五张夜间餐桌、两张厨房。只有三种图注，没单独标明冷色窗光。当时按一个简单的 RGB 条件筛查，十二张图的明显偏蓝像素各自不到 1%。蓝衣服也会被算进去，偏灰的冷色又可能漏掉。这个数字只能提醒我们回头看训练集。

| 红发店员试画 | 白胡子铁匠试画 |
| --- | --- |
| ![红发、围裙和短靴](../projects/pixel-lab/outputs/tavern/crew0-0.png) | ![白胡子与皮围裙](../projects/pixel-lab/outputs/tavern/crew1-0.png) |

这是两张独立角色试画。把它们缩到餐桌旁，轮廓还清不清楚、转身是否一致、能不能端着盘子走，仍需另测。不能把单张角色图当成已经完成的可玩角色。

## 把大厅固定下来之后

![原图，先看两张前桌和后柜台](../projects/pixel-lab/outputs/tavern/floor3-2.png)

| 同一输入，重绘强度 0.35 | 同一输入，重绘强度 0.55 |
| --- | --- |
| ![较低强度，柜台边还聚着人](../projects/pixel-lab/outputs/tavern/lock-floor3-2-35-mix.png) | ![较高强度，后柜台变空，客人围在前桌](../projects/pixel-lab/outputs/tavern/lock-floor3-2-55-mix.png) |

先看前桌，桌沿差距很小。再看吧台，聚在后面的人少了，中央的结构也变了。假如游戏要靠这里表现“客人在排队”，前桌几乎没动也救不了这张图。对照时要分开看空间、人数和正在发生的事。

开头那组白天和夜晚也暴露了同一个问题。它们没有做到只换光线。研究记录最后提出，在同一底图上只替换 daylight 和 moonlight，先对门、四盏灯和通道，再看邻近桌面。**那一组只是方案，未执行。** [当时的研究原文，第 33–35 和 51–52 节](../projects/pixel-lab/Research.md.txt)

## 同样要一间大厅，三个底模给了什么

| All in one Pixel Model | Dreamshaper PixelArt | Fantasy World |
| --- | --- | --- |
| ![酒馆外立面，和要求的室内不符](../projects/pixel-lab/outputs/CheckpointTrial/34-0.png) | ![室内餐桌和窗边的客人，镜头靠近人物](../projects/pixel-lab/outputs/CheckpointTrial/129879-0.png) | ![低处仰望横梁和柜台](../projects/pixel-lab/outputs/CheckpointTrial/11031-0.png) |
| ![色块分明的湖边房屋](../projects/pixel-lab/outputs/CheckpointTrial/34-2.png) | ![暮色、粉树和水中倒影](../projects/pixel-lab/outputs/CheckpointTrial/129879-2.png) | ![柔光下的尖顶小楼](../projects/pixel-lab/outputs/CheckpointTrial/11031-2.png) |

上下两排分别要求大厅和小镇，种子都是 814。第一列按模型用法多加了一个触发词。这是三套实际配置的比较。第一排没有一张适合直接当营业地图。第二排却很容易看出，哪些光线和远景可以拿来做题图。

最后的暮灯酒馆留下四份生成记录，都指向 Dreamshaper PixelArt v1.0。自训的两组权重没有进入这个版本。图是背景的一部分，玩家真正操作的世界由 Unity 承担。

![实际游戏里的大厅](../projects/early/hall.png)

[逐组看全部试画与参数](../projects/pixel-lab.md) · [角色和家具如何落进游戏](2026-12-tavern.md#哪些画面真的进了游戏) · [回到共同经历](../book/SUMMARY.md)

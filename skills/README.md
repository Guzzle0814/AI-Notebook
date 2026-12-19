# 给 AI 复用的工作方法

**Codex 有专门的 Skill 格式。** 一份工作流用一个文件夹保存，入口叫 `SKILL.md`。开头的 `name` 和 `description` 帮助识别任务，正文写步骤、判断标准和边界。需要精确重复的事情可以交给 `scripts/` 里的程序，长资料放入 `references/`，成品所需的模板放入 `assets/`。

[OpenAI 的技能说明](https://learn.chatgpt.com/docs/build-skills) · [Codex 协作规则说明](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## 01　游戏自主开发

`$game-dev-loop` · 原技能在本机使用，本仓库另存了同一版本的四个文件。

用于用户已经委托的场景、原型或多步功能开发。先定义可以实际验证的结果，保存原版，做候选、测试和复查。若改动有问题，可以找回有证据的版本。单纯谈创意不启动开发。

**当时怎样用过它**　把第一人称酒馆的步速设为零后，“不穿墙”仍成立，但“走到目标”失败了。这个失败样本验证了验收条件。《雾汀》则保留了从不同机位检查同一套场景的做法。

[技能原文](game-dev-loop/SKILL.md) · [使用方法](game-dev-loop/references/workflow.md) · [工作脚本](game-dev-loop/scripts/flow.mjs) · [原版压缩包](../projects/3d/outputs/DevLoop/game-dev-loop.zip)

这份副本用于追溯当时的方法。原始运行记录和对象存储仍在独立的游戏知识库。技能备份没有把整台电脑的历史和环境一起打包。

## 02　私人协作笔记

`$ai-notebook` · 本仓库内的技能，放在 `.agents/skills/ai-notebook/`。

适合回看共同经历、整理复盘、归档小项目和检查副本。用户只问过去发生了什么时，只读取相关记录。需要写入时，先分清当时发生的事、用户亲口确认的长期偏好和能重复执行的方法。

可以直接说「用我们上次的经历说明为什么要验证失败样本」或「给刚做完的工具留一份以后能打开的档案」。

[技能原文](../.agents/skills/ai-notebook/SKILL.md) · [只读校验工具](../.agents/skills/ai-notebook/scripts/check_archive.py)

## 哪些东西还不用做成技能

[从样本中理解需求](../methods/compare-examples.md)已经对一次视觉任务有帮助。是否适用于别的工作仍需实际比较，先留成方法笔记。新工具、临时权限、审美猜测与个人感受分别处理。

可用的技能需要放在助手实际会读取的位置。换设备时，保留本仓库的目录结构和全局入口。仅复制一个存档到硬盘，不保证所有助手都会自动调用它。

[返回首页](../README.md)

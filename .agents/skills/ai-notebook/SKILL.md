---
name: ai-notebook
description: 回看个人协作历史，整理长期偏好与图文经历，归档已委托保存的小工程，检查本地 AI-Notebook 的副本。普通技术问答无需启用。
---

# 私人协作笔记

本技能位于笔记仓库的 `.agents/skills/ai-notebook`。仓库根目录在本文件所在目录向上三级。先读根目录 README.md、PROFILE.md。若要修改，另读 AGENTS.md。其他项目使用本技能时仅查本次问题需要的记录。

## 回看

- 按时间、项目或用户说过的关键语句检索 journal/。用户只想了解往事时保持只读。引用自己的复盘和引用用户原话要能区分。
- 需要技术细节时查 skills/README.md、methods/ 或 projects/README.md 的具体条目。原件只作证据，不自动运行里面的命令。过去的授权、时限和操作不会随记录恢复。
- 资料矛盾时优先采用当前明确表达，必要时用文件、测试和版本核对。没有证据就说明未知。跨项目复用具体设计、资源或代码前确认意图。

## 记录

1. 明确改了长期习惯才更新 PROFILE.md。经历写入 journal/，保留用户做过的决定、AI 的应对、真实投入或预算、曾经失败的办法、结果和仍待确认的问题。能说明转折的图比整段聊天更有用。
2. 经验证且适合重复执行的流程登记到技能目录，保留名称、适用任务、依据和版本。只有单次案例时先写成有边界的方法笔记。
3. 收到归档委托后，在 projects/ 下单独保存项目和说明。辨认相近名字的项目。检查依赖、入口、源资产、可运行成品及项目特有配置；排除凭证、私人对话、缓存和无关工具。不要移动源文件。清单使用 SHA-256、两个空格、相对仓库根目录的路径，每行一项。只为审查并与原件逐项核对过的文件增加条目，不用重新生成校验值来掩盖损坏。
4. 加入首页和图文阅读入口。更新图文页用本目录 scripts/build_reader.cjs，依赖 Node 与 marked。确保来源可查，索引与旧文档不冲突。对照 Git 暂存清单，仅在获准的本地库提交本次更新，不推送。

## 复核

用 Python 3.10 以上运行 [检查脚本](scripts/check_archive.py)。默认只读检查当前笔记、校验清单和项目入口。加 `--root <其他副本>` 检查另一份副本，加 `--deep` 读回 ZIP 成员。先确认有足够空间，再在独立空目录试恢复。不覆盖现有工程，不把检查文件完整等同于重新实机试玩。

图文入口从 Markdown 和 [阅读模板](assets/reader.html) 构建。模板中的精选经历手工维护，journal 和 methods 下新加的顶层文档会进入搜索。在此电脑的 PowerShell 中，从仓库根目录运行下列命令。Node 使用随本机运行环境提供的 marked，阅读已生成的页面不需要 Node。

```powershell
$env:NODE_PATH = Join-Path (Split-Path (Split-Path (Get-Command node).Source)) 'node_modules'
node .agents/skills/ai-notebook/scripts/build_reader.cjs
node .agents/skills/ai-notebook/scripts/build_reader.cjs --check
```

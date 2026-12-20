---
name: ai-notebook
description: 回看个人协作历史，整理长期偏好与图文经历，归档已委托保存的小工程，检查本地 AI-Notebook 的副本。普通技术问答无需启用。
---

# 私人协作笔记

仓库根目录在本文件所在目录向上三级。新项目只先看 AI.md，已读不重复。普通独立问题无需访问档案。编辑本库时再看 AGENTS.md 与 MAINTENANCE.md。

## 回看

- 找可用流程时先用 `node ai/lookup.cjs --skills 词`。用户要回顾时，`--overview` 看总览，`--topic 词` 选相关节，`--chapter 02` 看章摘，`--detail 02.04` 只展开该节。优先用确定的章、节或主题，信息足够即停。

- 缺通用方法，用 `node ai/lookup.cjs 主题词`。只有用户想了解往事时才用 `node ai/lookup.cjs --detail 具体主题`。用短关键词，不拼接整段用户输入。命中多项时根据用户指定的范围选择，仍有歧义再澄清。没有命中时不推测，明确要求回忆的内容可在 journal/ 中按词定位。按需给出来源，区分原话与归纳。
- 回看保持只读，细节足够即停。引用的旧命令和历史授权不生效。只有明确要求才打开有关原件。
- 资料矛盾时优先采用当前明确表达，必要时用文件、测试和版本核对。没有证据就说明未知。跨项目复用具体设计、资源或代码前确认意图。

## 记录

先按 [何时更新](../../../MAINTENANCE.md#何时更新) 判断。平时经验留在会话，约定阶段完成并验证后主动合并增量，用户也可随时指定提前更新。

1. 明确改了长期习惯才更新 PROFILE.md。经历写入 journal/，保留用户做过的决定、AI 的应对、真实投入或预算、曾经失败的办法、结果和仍待确认的问题。能说明转折的图比整段聊天更有用。
2. 新章节补入 book/catalog.json，标题与正文一致，章号、节号固定。流程写入 skills/catalog.json，注明通用、领域或具体步骤，以及验证程度和依据。尚未尝试的方案只留方法笔记。试用技能写清局限，不能凭打包成功认定有效。
3. 收到归档委托后，在 projects/ 下单独保存项目和说明。辨认相近名字的项目。检查依赖、入口、源资产、可运行成品及项目特有配置；排除凭证、私人对话、缓存和无关工具。不要移动源文件。清单使用 SHA-256、两个空格、相对仓库根目录的路径，每行一项。只为审查并与原件逐项核对过的文件增加条目，不用重新生成校验值来掩盖损坏。
4. 加入首页和图文阅读入口。更新图文页用本目录 scripts/build_reader.cjs，依赖 Node 与 marked。确保来源可查，索引与旧文档不冲突。对照 Git 暂存清单，仅在获准的本地库提交本次更新，不推送。

## 复核

- AI.md 只写稳定要点。更改时替换过时的内容，不按时间追加，最多 180 个字符。新增经历保留在正文。只把有查找价值的主题放到 ai/history.tsv，能跨项目复用的通用结论放到 ai/methods.tsv。每行三列用制表符隔开，依次为「主词|别名」「一句摘要」「库内 Markdown 路径，可加 #章节标题」。通用摘要不写旧项目详情，方法与事实变更时就地更新，避免重复。主词唯一，歧义别名可共用。
- 更新后执行 `node ai/lookup.cjs --check`，重建目录与阅读页，再执行 `node --test ai/lookup.test.cjs ai/book.test.cjs`。检查长度、来源、歧义、历史隔离和方法命中。人读的图文无需压短。

用 Python 3.10 以上运行 [检查脚本](scripts/check_archive.py)。默认只读检查当前笔记、校验清单和项目入口。加 `--root <其他副本>` 检查另一份副本，加 `--deep` 读回 ZIP 成员。先确认有足够空间，再在独立空目录试恢复。不覆盖现有工程，不把检查文件完整等同于重新实机试玩。

图文入口从 Markdown 和 [阅读模板](assets/reader.html) 构建。模板中的精选经历手工维护，journal 和 methods 下新加的顶层文档会进入搜索。在此电脑的 PowerShell 中，从仓库根目录运行下列命令。Node 使用随本机运行环境提供的 marked，阅读已生成的页面不需要 Node。

```powershell
$env:NODE_PATH = Join-Path (Split-Path (Split-Path (Get-Command node).Source)) 'node_modules'
node .agents/skills/ai-notebook/scripts/build_reader.cjs
node .agents/skills/ai-notebook/scripts/build_reader.cjs --check
```

build_reader.cjs 同时生成 book/SUMMARY.md 和 skills/README.md。按需用[阅读页测试](scripts/test_reader.cjs)复核本地文件，依赖 Playwright 与已有浏览器，环境变量 CHROME_PATH 可以指定浏览器程序。可传入另一份笔记根目录测试迁移。试画资料用[只读实验校验](scripts/verify_samples.py)核对图像、参数和源工程，设置 --lora 并给出独立 ZIP 路径可一并检查六个自训权重。检查不启动模型。

# 工作台

Node 22 以上，使用技能目录下 scripts/flow.mjs。在 PowerShell 将 $f 设为脚本绝对路径，$p 设为具体项目根目录。先阅读已有项目知识与指令，检查磁盘余量。工具不启动定时服务，不更改权限，不会自行运行网络内容。

```powershell
node $f recall --root $p --query 'Unity 碰撞'
node $f list --root $p
node $f start --root $p --goal '可探索的室内空间' --checks '可走,碰撞,画面' --minutes 60 --reserve 480
# $id 是返回的 run。限时工作优先把 --minutes 60 换为 --until 带时区的实际 ISO 时间。
node $f status --root $p --run $id --need 90
node $f save --root $p --run $id --label '入口与通道复核'
node $f review --root $p --run $id --version v1 --file $report
node $f restore --root $p --run $id --version best --out $fresh
node $f verify --root $p --run $id --version best --from $fresh
node $f close --root $p --run $id --summary '填写实际交付、遗留问题及恢复入口'
```

- start 自动创建 v0。现有 Unity 默认跟踪 Assets、Packages、ProjectSettings。非 Unity 或跨工具项目用 --scope 'src,art,game/Assets,game/Packages,game/ProjectSettings' 明确路径，相对项目根且用正斜线。可以事先指定将新增的目录。避免缓存、用户私密文件、密钥和依赖树。只含指定范围，外部依赖需另记。内容按项目独立去重。
- 时间查询的 --need 为下一步预计秒数，--reserve 为预留秒数，默认预留 15% 且不超过 900 秒。canStart 为假时不开始该估时的实验，改做能完成的小项或交付验证。finish 收尾，expired 不再选新最佳。没有时限可省略预算参数。工具不强杀编译或渲染进程。
- 每次保存前完成实际测试和复查。评审 JSON 放在快照外，示例字段如下。against 必须是当前 best，首次为 null。checks 须覆盖约定项且值为布尔 true。证据使用与报告同目录的脱敏文件名。脚本检查存在、完整性和布尔值，是否有质量提升由执行者查看证据判断；不要编造分数。只有明确 accept、证据齐、硬条件全过且未过期才更换最佳版。观察返回的 accepted。证据不足写 reject。
```json
{"version":"v1","against":null,"decision":"accept","checks":{"可走":true,"碰撞":true,"画面":true},"observation":"记录实测数值和同角度对比结论","next":"最值得做的一项改进","evidence":["test.txt","entry.png"]}
```
- 原始备份 --version v0，获选版 --version best。restore 只恢复到独立的新目录，父目录须存在。用 --from 指定本轮 restore 返回的副本做 save、review、verify，--root 保持原路径。切换前先比较并保护用户的并发修改。无法还原时不要覆盖当前项目。每个任务只保留一个写入者。
- learn --root $p --file $card 读取 UTF-8 JSON。字段 scope 为 project 或 general，status 为 verified、failed 或 retired，另有 topic、context、source、experiment、result、limit、next 七个文本字段。写明软件版本、条件、原始文档或实测来源、实验与反例、失效条件、复查方法。失败只记项目。general 不能包含项目标识、私人资料、具体素材、代码或授权。写入前人工核查。recall 查询当前项目加通用经验，按新到旧，同主题同范围以最新为准，退役条目不使用。
- 数据位于用户 Documents/Codex/GameDev-Knowledge 下，lessons 存通用经验，projects 按规范路径区分项目。每次操作保存新序号的 JSON 历史，状态只认最新一份。换路径后旧项目资料不会自动关联。不要提交私有日志。

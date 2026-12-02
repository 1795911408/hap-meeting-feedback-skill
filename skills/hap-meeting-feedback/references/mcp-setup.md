# HAP MCP 启用和只读验收

Skill 导入与 HAP MCP 授权各自完成。先检查当前宿主是否已有 `hap_personal_mcp` 或同一 SaaS 地址的有效连接。已有连接时先启用、刷新或重新授权，保留其他服务。明道云 SaaS 地址为 `https://api.mingdao.com/mcp`。

## WorkBuddy

1. 从 [GitHub 仓库](https://github.com/1795911408/hap-meeting-feedback-skill) 下载并导入 `hap-meeting-feedback-workbuddy.zip`。通过终端确认可运行 `git --version` 与 `python3 --version`（Windows 可用 `py -3 --version`）。运行 `python3 scripts/verify_release.py` 验证仓库可匿名拉取。
2. 在「专家 · 技能 · 连接器 → 连接器」打开自定义连接器。有配置时检查是否已启用、信任和授权。缺少时，优先采用明道云「连接 AI」提供的 WorkBuddy 接入方式，或参照 [MCP 配置示例](mcp.workbuddy.example.json)，在本机连接器设置中将 `<YOUR_HAP_PAT>` 替换为自己的受权 HAP 个人访问令牌。已有其他服务时只合并 `hap_personal_mcp` 项。如安全中心关闭了自定义 MCP，需由用户按组织策略启用。
3. 把 [目标配置模板](route.example.json) 复制到本机 `~/.config/hap-meeting-feedback/route.json`，填写受权的组织、应用、工作表和视图 ID。`~` 表示当前用户主目录。运行 `python3 scripts/read_route.py` 核对格式。
4. 新建任务，通过「＋ → 连接器」启用 HAP 连接器，调用 `/hap-meeting-feedback`，提出「加载 GitHub 当前流程，只验证 HAP MCP 到本机配置的反馈工单目标，列出可用的读写工具」。验收应确认本轮 GitHub 提交，再完成组织、应用、表结构和一次记录列表读取，只汇报结果和工具状态。

授权、启用及新任务的操作入口见 [WorkBuddy 连接器说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector)和 [WorkBuddy 安全中心](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Permission-Modes)。

| 验收结果 | 处理方式 |
| --- | --- |
| 当前任务发现不了 HAP MCP | 在新任务的连接器列表启用，检查安全中心的自定义 MCP 与相关工具开关。 |
| 身份验证失败 | 本人重新授权或在客户端更新个人令牌，然后在新任务回测。 |
| 组织、应用或表读取失败 | 核对固定目标与该 HAP 账号的组织、应用或工作表访问权限。 |
| 读得到，缺少 `create_record`／`update_record` | 检查当前任务的工具开关和连接器授权范围。需要写入且仍缺工具时，保留草稿。 |
| 工具可调用，实际写入被拒绝授权 | 核对该账号对目标表和记录的新增或编辑权限，授权后从原草稿继续。 |

## Codex 与凭据

Codex 已在宿主环境安全配置并获授权使用 `HAP_MCP_TOKEN` 时，先核对 `codex mcp add --help`，再执行 `codex mcp add hap_personal_mcp --url https://api.mingdao.com/mcp --bearer-token-env-var HAP_MCP_TOKEN`。刷新后执行相同的只读验收。其他宿主使用其获授权的原生 MCP 接入方式。

个人令牌只在宿主提供的设置或安全凭据入口填写。GitHub 和 ZIP 中只分发占位符配置。遇到需要本人操作的步骤，列出具体缺项，保留待录入草稿。

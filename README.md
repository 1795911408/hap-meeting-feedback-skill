# HAP 反馈工单 Skill

本地入口版本 `1.3.0`。实际执行流程在 GitHub 的 `main` 维护。

- [下载 WorkBuddy 安装包](https://raw.githubusercontent.com/1795911408/hap-meeting-feedback-skill/refs/heads/main/dist/hap-meeting-feedback-workbuddy.zip)
- [阅读和维护执行流程](skills/hap-meeting-feedback/references/workflow.md)
- [安装与连接验收](skills/hap-meeting-feedback/references/mcp-setup.md)
- [目标配置模板](skills/hap-meeting-feedback/references/route.example.json)
- [WorkBuddy MCP 配置模板](skills/hap-meeting-feedback/references/mcp.workbuddy.example.json)

导入 ZIP 后，在本机使用 Git 和 Python 3 加载流程。在 `~/.config/hap-meeting-feedback/route.json` 配置自己的工单目标，并在 WorkBuddy 新任务中启用已获授权的 HAP MCP，再运行 `/hap-meeting-feedback`。

每次新任务或补填前，Skill 都从固定 GitHub 地址匿名拉取当前流程并核对本地入口。工单的查重、录入和回读使用当前会话的 HAP MCP。流程读取、目标核验或 MCP 失败时保留草稿。提交回执提供流程提交、工单编号与经权限保护的链接。

公开内容仅含流程、安装包和脱敏样例。工单目标、业务数据与 HAP 授权保存在各自本机或 HAP。远端流程变更会在下一轮生效，请只由受信任的维护者更新 `main`。

## 维护和发布

更新 `workflow.md` 后，已安装的 Skill 在下一轮加载新流程。修改入口或本地脚本时，递增版本并更新安装包。发布内容使用占位符配置，实际目标和 HAP 授权保存在各自本机。

从仓库根目录重建安装包。

```bash
mkdir -p dist
(
  cd skills
  zip -X ../dist/hap-meeting-feedback-workbuddy.zip \
    hap-meeting-feedback/SKILL.md \
    hap-meeting-feedback/references/mcp-setup.md \
    hap-meeting-feedback/references/mcp.workbuddy.example.json \
    hap-meeting-feedback/references/route.example.json \
    hap-meeting-feedback/scripts/audit_required.py \
    hap-meeting-feedback/scripts/read_route.py \
    hap-meeting-feedback/scripts/verify_release.py
)
```

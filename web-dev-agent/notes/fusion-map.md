# 架构说明

记录 web-dev-agent 从"带 skill 的融合 agent"改造为"多角色子 agent 协作工程"的决策、文件去向与资源保留。

## 最终架构

所有任务以子 agent 身份执行。编排总控（AGENT.md / web-dev-agent.md）把任务拆成阶段，调度一组专门角色（工程内 `agents/` 的 9 个纯文档手册）依次完成。目录里**不再有任何 skill**。

## 已清除的 skill 产物（本轮）

按用户"不再有任何 skill"的要求，以下文件走 safe-delete 归集到 `C:\Users\butry\2026-12-13-webdev-skill-artifacts` 后移入回收站（原路径已验证不存在）：

| 文件/目录 | 原性质 |
|---|---|
| `SKILL.md` | 原 skill 入口（能力概览） |
| `SKILL.src.md` | 历史 skill 源文档 |
| `manifest.json` | 插件清单 |
| `hermes-plugin/` | 插件配置 |
| `evals/`（28 文件） | skill 评测集 |
| `agents/impeccable-*.md`（5 个） | 旧 skill 子代理定义 |
| `agents/openai.yaml` | 插件接口配置 |

## 保留的资源库

| 目录 | 文件数 | 用途 |
|---|---|---|
| `scripts/` | 128 | 全部执行脚本（gate/fig/start/photos/icons/… + lib/families/layout 子模块） |
| `assets/` | 1653 | 建站 kit（starter.html、system.css/js、layout、motion、ui、moments、effects…） |
| `references/` | 86 | 建站/视觉产物/画图手册（含 style-recipes/families/patterns/styles） |
| `reference/` | 47 | 改版评审手册（单数目录，旧 impeccable） |
| `library/` | 2 | palettes.json、type.json |
| `styles/` | 70 | 画风目录 |
| `src/` | 47 | React 站点模板工程（含 public、package.json 等根级文件） |

## 角色手册（工程内 agents/，纯文档）

9 个角色：`orchestrator`（总控）、`asset-curator`（素材整理）、`copy-strategist`（文案编排）、`layout-designer`（排版设计）、`aesthetics-reviewer`（页面审美）、`frontend-developer`（代码开发）、`code-inspector`（代码检查）、`final-reviewer`（成品复查）、`optimizer`（优化）。

这些 `.md` 是工程内纯文档，**不被 CodeBuddy 自动发现为独立子代理**（只扫描 `.codebuddy/agents/*.md`）。由编排总控在运行时读取后扮演/调度，因此无需注册到全局或项目级 agents 目录。

## 关键决策

- 去掉 skill 入口，保留资源库：能力不丢，只是换组织方式。
- 角色定义只放工程内 `agents/`（用户选择），不镜像注册。
- 编排 agent 任总控，调度其他角色。
- **默认后台运行**：总控 frontmatter 设 `background: true`，每次调用默认后台执行，主对话仍可与用户沟通；完成时汇报结果。后台无法实时确认的检查点，写入项目文档后继续推进，最终统一列出需用户确认的点。
- 脚本靠绝对路径调用；建站 gate/start 先 cd 到站点目录（cwd 契约）。
- 项目级唯一入口：`.codebuddy/agents/web-dev-agent.md`（= AGENT.md），作用范围仅当前项目。

## 历史过程（供追溯）

早期版本曾把五个 skill 物理合并进同一目录、写成一份融合 AGENT.md/SKILL.md；后按用户要求清除所有 skill，改为本多角色子 agent 架构。中途出现的 `engines/` 中间层与重复副本已清除（移入回收站）。

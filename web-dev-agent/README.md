# web-dev-agent · 多角色子 agent 网站开发工程

这是一个**多子 agent 协作**的网站开发工程，不再包含任何 skill。所有任务以子 agent 身份执行：编排总控把任务拆成阶段，调度一组专门角色（素材整理、文案编排、排版设计、页面审美、代码开发、代码检查、成品复查、优化）依次完成。

**默认后台运行**：`web-dev-agent` 的 frontmatter 设了 `background: true`，每次调用默认在后台执行，主对话仍可与用户沟通；完成时把结果汇报给用户。后台无法实时确认的检查点，把设计决策写入项目文档后继续推进，最终统一列出需用户确认的点。

## 工程结构

```
.codebuddy/
├── agents/
│   └── web-dev-agent.md              # 唯一注册入口（= AGENT.md，编排总控）
└── web-dev-agent/                    # 工程根
    ├── AGENT.md                      # 编排总控定义（权威副本，内容 = 激活副本）
    ├── README.md                     # 本文件
    ├── notes/fusion-map.md           # 架构说明
    ├── agents/                       # 9 个角色手册（纯文档，不自动发现）
    │   ├── orchestrator.md           # 编排总控
    │   ├── asset-curator.md          # 素材整理
    │   ├── copy-strategist.md        # 文案编排
    │   ├── layout-designer.md        # 排版设计
    │   ├── aesthetics-reviewer.md    # 页面审美
    │   ├── frontend-developer.md     # 代码开发
    │   ├── code-inspector.md         # 代码检查
    │   ├── final-reviewer.md         # 成品复查
    │   └── optimizer.md              # 优化
    ├── scripts/ assets/ references/ reference/ library/ styles/  # 资源库
    └── src/ public/ package.json …  # React 站点起步模板
```

**重要**：角色定义只放工程内 `agents/`，是纯文档角色手册，不会被 CodeBuddy 自动发现为独立子代理。由编排总控（AGENT.md / web-dev-agent.md）在运行时读取手册、声明角色身份并扮演/调度。

## 角色名册

| 角色 | 手册 | 职责 | 只读? |
|---|---|---|---|
| 编排总控 | orchestrator.md | 拆阶段、选序列、调度、汇总 | — |
| 素材整理 | asset-curator.md | 真实素材/品牌资产、brand-spec.md | 否 |
| 文案编排 | copy-strategist.md | 真实文案、h1/事实、分屏计划 | 否 |
| 排版设计 | layout-designer.md | Design Read、五 dial、设计系统、dealt | 否 |
| 页面审美 | aesthetics-reviewer.md | 5 维评审、反套路、品牌识别 | 是 |
| 代码开发 | frontend-developer.md | HTML/CSS/JS/React、状态、fig.json | 否 |
| 代码检查 | code-inspector.md | 质量/可访问性/响应式/React 规则 | 是 |
| 成品复查 | final-reviewer.md | gate 门禁、看截图、对照 brief | 是 |
| 优化 | optimizer.md | 性能/体积/微交互/一致性 | 否 |

## 调度序列

| 任务类型 | 角色序列 |
|---|---|
| 全新网站 | 素材整理 → 文案编排 → 排版设计 →（检查点1）→ 代码开发 → 代码检查 → 页面审美 → 成品复查 →（必要时）优化 |
| 改版评审 | 素材整理 → 文案编排 → 排版设计 → 页面审美 → 代码开发 → 代码检查 → 成品复查 |
| 单件视觉产物 | 素材整理 → 文案编排 → 排版设计 →（检查点1）→ 代码开发 → 页面审美 → 代码检查 |
| 代码画图 | 文案编排 → 代码开发 → 成品复查 |
| 优化迭代 | 代码检查 → 优化 → 成品复查 |

## 工作方式

所有任务以子 agent 身份执行：总控声明当前角色 → Read 该角色手册 → 按手册工作 → 写交接 → 下一角色。设计系统声明后、v0 草稿后真的停等用户确认。成品必经成品复查跑 gate、看截图、对照 brief；未通过项如实列出。

## 前置条件

- Node.js ≥ 22（建站门禁；当前 v24，满足）
- Chrome / Edge / Chromium（门禁与 PDF/PNG；本机已装 Chrome + Edge）
- Python 3（当前 3.14，满足）；画图仅需 Node 18+ 无依赖

缺浏览器时如实告知并降级，不谎称已验收。脚本一律绝对路径调用；gate/start 先 cd 到站点目录。

## 双副本同步

`AGENT.md`（工程内权威）与 `../web-dev-agent.md`（项目级激活入口）内容必须一致。修改后同步：

```bash
cp .codebuddy/agents/web-dev-agent/AGENT.md .codebuddy/agents/web-dev-agent.md
```

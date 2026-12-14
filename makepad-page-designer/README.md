# makepad-page-designer · Makepad 2.0 页面生成子 agent

把 Makepad 2.0 页面需求做成可编译、好看、主题一致的完整工程：设计系统 → 布局骨架 → 组件 → SDF/着色器 → 动效 → 自检。

知识全部收在 `knowledge/`，不依赖任何外部 Skill；由 agent 按需读取。

## 工程结构

```
makepad-page-designer/
├── AGENT.md                    # 权威入口（子 agent 定义）
├── makepad-page-designer.md    # 同内容副本，用于同步注册
├── README.md                   # 本文件
├── knowledge/                  # 14 个主题全量知识
│   ├── INDEX.md                # 主题路由与直达
│   ├── design-judgment/
│   ├── app-structure/
│   ├── dsl/
│   ├── layout/
│   ├── widgets/
│   ├── events/
│   ├── animation/
│   ├── shaders/
│   ├── splash/
│   ├── theme/
│   ├── vector/
│   ├── performance/
│   ├── troubleshooting/
│   └── migration/
└── templates/starter/          # 可直接 cargo run 的页面骨架
    ├── Cargo.toml
    └── src/main.rs
```

每个主题目录含 `README.md`（规则与速查）与 `references/`（完整属性表、示例、模式）。

## 安装（用户级，所有项目可用）

```bash
mkdir -p ~/.codebuddy/agents
cp ~/Desktop/sub-agents/makepad-page-designer/AGENT.md \
   ~/.codebuddy/agents/makepad-page-designer.md
mkdir -p ~/.codebuddy/agents/makepad-page-designer
cp -r ~/Desktop/sub-agents/makepad-page-designer/knowledge \
      ~/Desktop/sub-agents/makepad-page-designer/templates \
      ~/.codebuddy/agents/makepad-page-designer/
```

子 agent 的知识库与模板必须与注册文件一起安装：agent 内写死了
`AGENT_DIR = C:/Users/butry/.codebuddy/agents/makepad-page-designer`。
新会话生效。项目级安装时把资源放到 `<项目>/.codebuddy/agents/makepad-page-designer/` 并改 AGENT_DIR，项目级优先。

## 调用

主对话直接说需求即可，例如：

- "用 Makepad 2.0 做一个深色数据看板，包含指标卡和最近活动"
- "把这个 Makepad 页面重构成更好的视觉层级"
- "给设置页补上明暗主题适配和空状态"

也可以显式点名：`使用 makepad-page-designer 子 agent 生成页面`。

## 行为约定

- **前台运行**：设计系统与骨架阶段需要用户确认，不设 `background: true`。
- **输出目录**：未指定时写到当前工作目录的 `output/<项目名>/`。
- **真实验证**：交付前在工程内跑 `cargo check`；未跑或失败会如实标注。
- **设计检查点**：先给 `DESIGN.md`（色彩、字阶、间距、圆角、密度、动效），确认后再写页面。

## 双副本同步

`AGENT.md` 与 `makepad-page-designer.md` 必须一致，修改后执行：

```bash
BASE=~/Desktop/sub-agents/makepad-page-designer
cp "$BASE/AGENT.md" "$BASE/makepad-page-designer.md"
cp "$BASE/AGENT.md" ~/.codebuddy/agents/makepad-page-designer.md
cp -r "$BASE/knowledge" "$BASE/templates" ~/.codebuddy/agents/makepad-page-designer/
```

## 知识来源

Makepad 2.0（makepad-widgets main 分支）。14 个主题的正文与 references 均在 `knowledge/`。

## 前置条件

Rust 1.85+（edition 2024）。首次 `cargo check` 需要联网拉取 makepad main 分支依赖。

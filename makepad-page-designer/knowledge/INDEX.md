# Makepad 2.0 知识库索引

> 路径提示：知识示例多来自 makepad 仓库内部，写作 crate::makepad_widgets::...；独立工程改用 makepad_widgets::...，以入口手册的工程骨架为准。

14 个主题，覆盖从项目骨架到着色器的全部 Makepad 2.0 页面开发知识。入口手册按需读取；每个主题目录含 `README.md`（速查与规则）和 `references/`（完整参考）。

## 读取原则

1. 先读本页定位主题，再读对应 `README.md`。
2. 需要完整 API、属性表、示例时，继续读该目录 `references/` 下的文件。
3. 设计与架构问题同时读 `design-judgment`；语法与属性以其余主题为准，冲突时以具体主题为准。
4. 遇到报错、空白、点不动、文字消失，直接读 `troubleshooting`。

## 主题路由

| 主题 | 目录 | 何时读 | 关键内容 |
|---|---|---|---|
| 设计判断 | `design-judgment/` | 架构、状态管理、组件拆分、"应该怎么设计" | Elm 架构、展示/容器组件、GPU 帧模型、CSS 心智模型边界 |
| 应用结构 | `app-structure/` | 新建工程、`app_main!`、Cargo、运行与热重载 | Rust/Splash 分工、初始化顺序、`from_script_mod`、音频 API |
| DSL 语法 | `dsl/` | 写 `script_mod!`、属性、注册、模板 | 冒号语法、`:=`、`+:`、`let`、`mod.widgets`、注册顺序、9 类坑 |
| 布局 | `layout/` | 尺寸、Flow、Fill/Fit、间距、对齐、滚动 | Walk/Layout 两套规则、Inset、模态定位、7 种页面骨架 |
| 组件目录 | `widgets/` | 选控件、查属性、PortalList/Dock/Modal | 容器、文本、按钮、开关、输入、媒体、列表、导航、Dock |
| 事件与动作 | `events/` | 点击、输入、定时器、HTTP、Rust↔Splash | `on_click`/`on_render`、`MatchEvent`、`script_eval!`、`ids!` |
| 动画 | `animation/` | hover、状态过渡、循环、关键帧 | Animator groups、Forward/Snap/Loop、ease、`default: @off` |
| 着色器 | `shaders/` | 自定义背景、SDF 形状、光效、粒子 | `pixel: fn()`、预乘 alpha、Sdf2d、DrawQuad、实例化 |
| Splash 脚本 | `splash/` | 脚本语法、流式求值、Canvas、热重载 | `use`、状态、函数、控制流、Canvas HTTP/WS、求值差异 |
| 主题 | `theme/` | 颜色、字体、间距、明暗切换 | `theme.color_*`、`theme.font_*`、`theme.space_*`、三套内置主题 |
| 矢量图形 | `vector/` | SVG 路径、渐变、滤镜、Tween | `Vector{}`、`Svg{}`、Path、Gradient、DropShadow、Tween |
| 性能 | `performance/` | 卡顿、GC、批处理、大列表、调试 | `new_batch`、纹理缓存、`mod.gc`、`on_render` 作用域、ViewOptimize |
| 排错 | `troubleshooting/` | 任何异常现象 | 31 个坑：0 高度、文字不可见、命名覆盖、颜色解析、注册顺序等 |
| 迁移 | `migration/` | 从 1.x 升级 | `live_design!`→`script_mod!`、派生宏改名、生命周期改名、语法映射 |

## 常用直达

- 新工程骨架：`app-structure/references/app-boilerplate.md`
- 完整 DSL 语法：`dsl/references/dsl-syntax-reference.md`
- 属性系统（Walk/Layout/Draw）：`dsl/references/property-system.md`
- 页面骨架与对齐：`layout/references/layout-patterns.md`
- 组件全表：`widgets/references/widget-catalog.md`
- 高级组件（PortalList/Dock/自定义）：`widgets/references/widget-advanced.md`
- 事件模式：`events/references/event-patterns.md`
- 主题全部变量：`theme/references/theme-variables.md`
- SDF2d API：`shaders/references/sdf2d-reference.md`
- 着色器语法：`shaders/references/shader-reference.md`
- Splash 语言手册：`splash/references/splash-language-reference.md`
- 错误与修复：`troubleshooting/references/error-solutions.md`

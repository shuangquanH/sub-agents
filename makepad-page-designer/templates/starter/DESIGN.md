# Starter 设计说明

## 定位

克制、专业、工具感。用于工作台/看板类页面的起步骨架，不追求营销页的夸张视觉。

## 主题

深色（`mod.themes.dark`）。所有颜色来自 `theme.*`，切换 light 不需要改页面代码。

## 色彩

| 用途 | Token |
|---|---|
| 页面底 | `theme.color_bg_app` |
| 页头/页脚/卡片 | `theme.color_bg_container` |
| Hero 重点区 | `theme.color_bg_highlight_inline` |
| 主文字 | `theme.color_label_inner` |
| 次要文字/元信息 | `theme.color_label_inner_inactive` |
| 强调（关键指标） | `theme.color_highlight` |

## 字阶

| 层级 | Token | 实际 |
|---|---|---|
| 页面主标题 | `theme.font_size_1` | 30 |
| 指标数字 | `theme.font_size_1` + bold | 30 |
| 正文/活动标题 | `theme.font_size_p` | 10 |
| 小标题 | `theme.font_size_4` | 12.5 |
| 元信息 | `theme.font_size_code` | 9 |

## 间距

3px 网格。页面左右 28，区块内 18–28，卡片内 18，元素间 6–12。区块纵向 18。

## 圆角

卡片 8，Hero 12，控件走主题默认 5。

## 密度

工具型紧凑：卡片内边距 18，活动行高度由内容决定，触控目标 ≥ 40。

## 动效

仅控件自带 hover/pressed 反馈，页面不加装饰性循环动效。主按钮点击更新状态栏，作为状态链路示例。

## 结构

页头（固定）→ 滚动主体（Hero / 指标行 / 最近活动）→ 页脚（固定）。

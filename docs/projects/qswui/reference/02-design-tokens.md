---
layout: DocLayout
sidebar: false
title: '02 Design Token 参考'
tagline: '74 个 token 的分组、默认值、三套主题覆盖与编译期 mixin'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'CSS Variables + Sass'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Design Token 是 Qsw UI 换肤能力的基础：全部视觉值以 CSS 变量声明，组件样式只消费 `var(--qsw-*)`，不出现硬编码色值或尺寸。当前定义 74 个 token（产物 `:root` 74 处定义 + `.dark` 覆盖 20 处），分四大文件管理：`index.scss`（基础 + 汇总）、`_dark.scss`（暗色覆盖 mixin `qsw-dark-tokens`）、`_seasons.scss`（12 季节色板 + 护眼暖色）、`_tokens.scss`（编译期 mixin，如 `border-with-opacity`）。本篇给出 token 分组全表、默认值、三套主题对照与合规约束；如何使用见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。

权威来源：`packages/ui/src/styles/` 四个文件与 `docs-new/guide/design-token.md`。token 由 `check-tokens.cjs` 在构建与 CI 中强制——组件样式不得硬编码视觉值，编译期加工只能调用 mixin。

## 核心特性

- **74 个 token，11 组** — 覆盖品牌色、语义色、文本、边框、背景、圆角、阴影、字体、间距、动效与组件尺寸。
- **职责固定的四文件** — 基础/暗色/季节/编译期 mixin 各司其职，`check-tokens` 只扫描 `src/components`，mixin 文件不在扫描范围。
- **边框宽度与透明度独立** — `--qsw-border-width` 管粗细、`--qsw-border-opacity`（0~1）管不透明度，经 `color-mix` 应用。
- **默认按钮专属 token** — `--qsw-btn-default-bg/-bg-hover/-border`，亮/暗/护眼三套各有可见取值，避免透明底+透明边导致按钮隐形。
- **语义色浅底** — `--qsw-primary-soft` 等供 Alert 等组件用浅色背景，暗色下覆盖为低透明度品牌色。
- **Tooltip 独立底色** — `--qsw-tooltip-bg` 暗色提亮一档，避免与面板融合。
- **主题全覆盖** — 亮色默认值、暗色覆盖、护眼暖色/12 季节色板。

## 使用场景

- **品牌换色**：改 `--qsw-primary` / `-hover` 与语义色，组件主色整体改变。
- **暗色适配**：`.dark` class 下覆盖 20 个 token，配合 `useDark()`。
- **护眼/季节主题**：从 `_seasons.scss` 取暖色或季节色板整组覆盖。
- **细调边框**：分别调 `--qsw-border-width` 与 `--qsw-border-opacity`，实现「弱化但仍占位」的描边。
- **编译期加工**：用 `_tokens.scss` 的 mixin 处理透明度等需编译参与的值。

## 快速上手

### 基础 token 全表

颜色（品牌与语义）：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-primary` / `-hover` | `#0080ff` / `#0066cc` | 品牌主色 |
| `--qsw-success` / `-hover` | `#22c55e` / `#16a34a` | 成功 |
| `--qsw-warning` / `-hover` | `#eab308` / `#ca8a04` | 警告 |
| `--qsw-danger` / `-hover` | `#ef4444` / `#dc2626` | 危险 |
| `--qsw-primary-soft` 等 | 浅底 | 语义色浅底，Alert 用；暗色下覆盖为低透明度 |

文本与边框：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-text` / `--qsw-text-inverse` | `#4b5563` / `#ffffff` | 正文/反色 |
| `--qsw-text-muted` / `-hover` | `#6b7280` / `#374151` | 次级文本 |
| `--qsw-border-color` / `-transparent` | `#d1d5db` / `transparent` | 边框色 / 透明边框（hover/plain 态） |
| `--qsw-border-width` / `--qsw-border-opacity` | `1px` / `1` | 粗细 / 不透明度（独立维度） |
| `--qsw-control-border` | — | 表单控件可见边框（暗色下保持可见） |

背景与默认按钮：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-bg-transparent` / `-plain` | `transparent` / `#e5e7eb` | 透明 / 弱底色 |
| `--qsw-bg-panel` / `-mask` | `#ffffff` / `rgba(0,0,0,.5)` | 面板 / 遮罩 |
| `--qsw-bg-subtle` | — | 骨架屏/进度轨道弱底色 |
| `--qsw-tooltip-bg` | — | Tooltip 气泡底色，暗色提亮 |
| `--qsw-btn-default-bg` / `-bg-hover` / `-border` | `#ffffff` / `#f3f4f6` / `#d1d5db` | 默认按钮（亮色值） |

字体、圆角、阴影、尺寸：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-font-family` | 系统字体栈（PingFang SC、Microsoft YaHei 等） | 字体族 |
| `--qsw-font-sm/md/lg/xl` | `12/14/16/20px` | 字号 |
| `--qsw-font-weight-normal/-semibold` | `400/600` | 字重 |
| `--qsw-line-height-none/sm/md/lg/xl` | `1/12/14/16/24px` | 行高 |
| `--qsw-radius-sm/radius/lg/pill` | `4/6/8px` / 胶囊 | 圆角四档 |
| `--qsw-shadow-sm/panel/lg` | 三档逐档加深 | 阴影 |
| `--qsw-z-modal` | `9999` | 弹窗层级 |
| `--qsw-space-1` ~ `-6` | `4/8/12/16/20/24px` | 间距 |
| `--qsw-modal-width` | `480px` | 弹窗宽度 |

动效与状态：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-duration-fast/normal/spin` | `0.15s/0.3s/0.8s` | 动效时长 |
| `--qsw-easing` | `ease` | 缓动函数 |
| `--qsw-scale-pressed` / `--qsw-modal-scale-from` | `0.95` / `0.5` | 缩放 |
| `--qsw-opacity-disabled/-hover` | `0.6` / `0.8` | 禁用/悬浮透明度 |
| `--qsw-focus-ring` | `rgba(31,41,55,.2)`（暗色 `.25`） | 聚焦环 |

### 三套主题关键差异

默认按钮在三套主题下的取值（避免暗色/护眼按钮隐形）：

| 主题 | 底色 | 描边 |
| --- | --- | --- |
| 亮色 | `#ffffff` | `#d1d5db` |
| 暗色 | `#3a424e` | `#556070` |
| 护眼 | `#3d3529` | `#6b5e4a` |

边框透明度通过 `_tokens.scss` 的 `border-with-opacity` mixin + `color-mix` 应用：

```scss
// 概念示意：实际 mixin 见 packages/ui/src/styles/_tokens.scss
border-color: color-mix(in srgb, var(--qsw-border-color) calc(var(--qsw-border-opacity) * 100%), transparent);
```

### 覆盖示例

```css
:root {
  --qsw-primary: #7c3aed;
  --qsw-radius: 10px;
  --qsw-border-opacity: 0.5; /* 弱化描边但仍占位 */
}
```

验证：主色变紫、圆角变大、描边半透明；组件源码零改动。

## 配置

四个样式文件的职责边界如下（改 token 时按职责归位）。

| 文件 | 职责 | 是否被 check-tokens 扫描 |
| --- | --- | --- |
| `styles/index.scss` | `:root` 基础定义 + `@use` 汇总 | 否（定义文件） |
| `styles/_dark.scss` | `qsw-dark-tokens` mixin，暗色覆盖 20 处 | 否 |
| `styles/_seasons.scss` | 12 季节色板 + 护眼暖色 | 否 |
| `styles/_tokens.scss` | 编译期 mixin（边框透明度等） | 否 |
| `components/**/*.scss` | 只消费 `var(--qsw-*)` | 是（强制合规） |

文档站演示面板对边框设了下限（宽度 ≥1px、透明度 ≥10%），公开 token 不设此限制——详见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| token 覆盖不生效 | 引入顺序 / 选择器优先级 | 自定义 CSS 在 `style.css` 之后；`:root` 覆盖不被更高优先级冲掉 |
| check-tokens 失败 | 组件里是否写了色值/尺寸 | 只能用 `var(--qsw-*)`；编译期加工用 mixin |
| 边框拖没 | 演示面板下限 | 面板夹到 ≥1px/≥10%；公开 token 允许设为 0 |
| 暗色按钮隐形 | 是否用了透明底 token | 默认按钮用专属 `--qsw-btn-default-*` |
| token 数对不上 | 产物 `:root` 定义数 | 74 是取证时快照，增减 token 后以源码为准 |

<div class="faq">
  <div class="faq-item">
    <h4>74 个 token 是硬约束吗？</h4>
    <p>不是，是取证时的快照。token 可随组件迭代增减；约束在于「组件只能消费变量、不能硬编码」，而非数量固定。数量变化后以 <code>styles/index.scss</code> 与产物为准。</p>
  </div>
  <div class="faq-item">
    <h4>为什么不直接写颜色，要走 color-mix？</h4>
    <p>为了让边框宽度与透明度成为两个可独立调节的维度：<code>opacity</code> 低时描边弱化但仍占 1px 空间，避免布局跳动。<code>color-mix</code> 由 mixin 封装，组件侧只传变量。</p>
  </div>
  <div class="faq-item">
    <h4>可以在运行时改 token 吗？</h4>
    <p>可以，CSS 变量本身动态。文档站的 Token 设置面板就是运行时改 <code>--qsw-*</code> 实时预览；持久化与否由业务方决定。</p>
  </div>
</div>

换肤操作见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)；合规校验见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

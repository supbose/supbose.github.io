---
layout: DocLayout
sidebar: false
title: '03 换肤与暗色模式'
tagline: '覆盖 Design Token 换肤、useDark 三态切换与亮/暗/护眼三套主题'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'CSS Variables + Sass mixin + Vue composable'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 的主题体系建立在 74 个 `--qsw-*` CSS 变量之上：组件样式只消费变量、不写死视觉值，因此换肤只需覆盖变量，无需改动组件源码。本篇讲三件事：如何覆盖 token 换肤、如何用 `useDark()` composable 做 light/dark/auto 三态切换、以及仓库内置的亮色/暗色/护眼（季节色板）三套主题与文档站演示面板的下限约束。完整 token 清单与默认值见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。

主题定义分布在 `packages/ui/src/styles/` 四个文件：`index.scss`（`:root` 基础定义 + `@use` 汇总）、`_dark.scss`（暗色覆盖 mixin `qsw-dark-tokens`）、`_seasons.scss`（12 季节色板 + 护眼暖色）、`_tokens.scss`（编译期 mixin，如边框透明度 `border-with-opacity`）。四者职责固定，由 `check-tokens.cjs` 在构建与 CI 中强制组件不出现硬编码视觉值。

## 核心特性

- **变量覆盖即换肤** — 在全局 CSS 覆盖任意 `--qsw-*` 变量即可生效，组件源码零改动。
- **三种主题模式** — `useDark()` 支持 `light`（显式亮）/ `dark`（显式暗）/ `auto`（跟随系统 `prefers-color-scheme`）。
- **三套内置色板** — 亮色默认、暗色覆盖、护眼暖色（季节色板中的暖色），覆盖 12 季节色。
- **局部换肤** — `useDark()` 的 `target` 选项可传元素或返回元素的函数，实现页面局部主题而不影响全局。
- **持久化** — 主题选择写入 `localStorage`，默认键名 `qsw-theme`，可自定义 `storageKey`。
- **边框双维度** — `--qsw-border-width`（粗细）与 `--qsw-border-opacity`（0~1 透明度）独立，经 `_tokens.scss` 的 `color-mix` mixin 应用。
- **token 合规强制** — 组件样式只能用 `var(--qsw-*)`，编译期加工只能用 mixin；违规在 lint/build/CI 阶段失败。

## 使用场景

- **品牌换色**：覆盖 `--qsw-primary` / `-hover` 等品牌色 token，把默认蓝 `#0080ff` 换成品牌色。
- **暗色适配**：调用 `useDark()`，让组件跟随系统或用户选择切换亮暗。
- **护眼模式**：切到季节色板护眼暖色，适合长时间阅读场景。
- **局部主题**：给某个容器单独设 `target`，在亮色页面中局部呈现暗色区块。
- **文档站演示**：docs-new 的 Token 设置面板实时调节变量预览效果——面板对边框宽度/透明度设了下限（见「注意事项」）。

## 快速上手

### 前置条件

- 已按[安装与引入](/projects/qswui/guide/01-getting-started.html)引入组件与全局样式。
- 了解 CSS 变量基础；自定义 Sass mixin 需能编译仓库 `src/styles/`。

### 覆盖 token 换肤

```css
/* 全局样式，例如 src/theme.css，在 style.css 之后引入 */
:root {
  --qsw-primary: #7c3aed;      /* 品牌紫 */
  --qsw-primary-hover: #6d28d9;
  --qsw-radius: 10px;          /* 更大圆角 */
  --qsw-font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}
```

验证：页面上按钮主色变为紫色、圆角变大；`getComputedStyle(document.documentElement).getPropertyValue('--qsw-primary')` 返回 `#7c3aed`。

### 使用 useDark

```ts
import { useDark } from '@qingshu/ui'

const { mode, setMode, toggle } = useDark()
// mode: Ref<'light' | 'dark' | 'auto'>
setMode('dark')   // 显式暗色
toggle()          // 在 light/dark 间切换
```

`useDark()` 的三种模式与 DOM 标记对应关系：

| 模式 | DOM 标记 | 行为 |
| --- | --- | --- |
| `dark` | `.dark` + `[data-theme='dark']` | 强制暗色 |
| `light` | `.light` + `[data-theme='light']` | 显式亮色，覆盖系统暗色偏好 |
| `auto` | 不写标记 | 交给 `@media (prefers-color-scheme: dark)` |

验证：切换后 `<html>` 的 class/属性按表变化，组件颜色随之改变；刷新页面后主题保持（localStorage 持久化）。

### 局部换肤

```ts
const panelRef = ref<HTMLElement>()
useDark({ target: () => panelRef.value, storageKey: 'panel-theme' })
```

`target` 接受元素或返回元素的函数；传 `attribute: null` 可只用 class 控制、不写 `data-theme`。验证：只有该容器内组件切换主题，页面其他部分不变。

### 护眼暖色

护眼暖色在 `_seasons.scss` 的季节色板中定义，作为一套覆盖值使用。在文档站 Token 设置面板切换到护眼主题即可预览；业务项目可参照 `_seasons.scss` 的暖色变量在业务 CSS 中整组覆盖。验证：背景转暖、默认按钮变为 `#3d3529` 底 + `#6b5e4a` 描边。

## 配置

`useDark()` 的完整选项如下。

| 选项 | 默认值 | 说明 |
| --- | --- | --- |
| `storageKey` | `'qsw-theme'` | localStorage 键名 |
| `target` | `document.documentElement` | 挂载目标，元素或返回元素的函数（支持局部换肤） |
| `attribute` | `'data-theme'` | 主题属性名；传 `null` 则只用 class 控制 |
| `darkClass` | `'dark'` | 暗色 class 名 |
| `lightClass` | `'light'` | 亮色 class 名（覆盖系统暗色偏好） |

关键 token 默认值（完整 74 个见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)）：

| Token | 默认值 | 说明 |
| --- | --- | --- |
| `--qsw-primary` / `-hover` | `#0080ff` / `#0066cc` | 品牌主色 |
| `--qsw-text` / `-inverse` | `#4b5563` / `#ffffff` | 正文/反色 |
| `--qsw-border-width` | `1px` | 边框粗细（与透明度独立） |
| `--qsw-border-opacity` | `1` | 边框不透明度 0~1 |
| `--qsw-btn-default-bg` | `#ffffff` | 默认按钮底色（暗色 `#3a424e`，护眼 `#3d3529`） |
| `--qsw-radius` | `6px` | 默认圆角 |
| `--qsw-z-modal` | `9999` | Modal 层级 |

三套主题的默认按钮取值对照：

| 主题 | 底色 | 描边 |
| --- | --- | --- |
| 亮色 | `#ffffff` | `#d1d5db` |
| 暗色 | `#3a424e` | `#556070` |
| 护眼 | `#3d3529` | `#6b5e4a` |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 覆盖 token 不生效 | 覆盖选择器优先级与引入顺序 | 自定义 CSS 需在 `style.css` 之后引入；`:root` 覆盖要不被更高优先级规则冲掉 |
| 暗色下按钮「隐形」 | 是否用了 `--qsw-bg-transparent` 给默认按钮 | 默认按钮有专属 `--qsw-btn-default-*` token，亮/暗/护眼各有可见取值 |
| 边框拖到 0 消失 | 文档站演示面板有下限约束 | 面板把宽度夹到 ≥1px、透明度 ≥10%；公开 token 仍允许设为 0（做无边框按钮） |
| 局部换肤没隔离 | `target` 是否正确传入 | 不传 target 时作用于 `document.documentElement`（全局） |
| token 校验失败 | 组件样式是否硬编码颜色 | 必须用 `var(--qsw-*)`，编译期加工用 `_tokens.scss` mixin |

<div class="faq">
  <div class="faq-item">
    <h4>为什么演示面板要设边框下限，而公开 token 不设？</h4>
    <p>演示面板的职责是「始终让用户看见按钮」，所以把宽度夹到 ≥1px、透明度 ≥10%，避免拖到底时彩色轮廓按钮消失；<code>@qingshu/ui</code> 作为库则允许业务方把 opacity 设为 0 做无边框设计。这是演示层的约束，不是库的约束。</p>
  </div>
  <div class="faq-item">
    <h4>auto 模式下为什么没有 .dark class？</h4>
    <p>auto 交给 CSS 媒体查询 <code>@media (prefers-color-scheme: dark)</code>，不写任何标记，这样组件样式随系统偏好自动切换；显式 lock 到 dark/light 时才写 class 与 data-theme。</p>
  </div>
  <div class="faq-item">
    <h4>能在运行时动态新增 token 吗？</h4>
    <p>CSS 变量是动态的，可随时在任意选择器上覆盖；但组件样式引用的变量名是构建期固定的，新增变量名需要在 <code>index.scss</code> 定义并让组件消费它，否则新变量不会被任何组件使用。</p>
  </div>
</div>

全部 token 见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)；合规校验见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

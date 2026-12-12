---
layout: DocLayout
sidebar: false
title: '34 Svg 图标'
tagline: '通用 SVG 图标容器，支持三种数据源：**svg 标签字符串**（内联渲染，可动态着色）、**base64 数据 UR'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vue 3 SFC + Tailwind + CSS'
---

[← 返回 Qsw UI](/projects/qswui/)

<script setup>
import QswComponentPreview from '../.preview/QswComponentPreview.vue'
</script>

<qsw-component-preview component="svg" />


## 介绍

Svg（`qsw-svg`）是 Qsw UI 组件库中的第 34 个组件，权威实现位于 `packages/ui/src/components/Svg/`。通用 SVG 图标容器，支持三种数据源：**svg 标签字符串**（内联渲染，可动态着色）、**base64 数据 URI** 与**本地文件路径**（img 模式加载）。

本页是它的独立参考专题：给出能力概览、可复制示例、完整 API 表、类型定义与三形态覆盖情况。组件总数与三处一致性由 CI 脚本 `check-component-sync.cjs` 以 `src/index.ts` 的 `components` 数组为基准强制校验，本页属于该基准派生的文档站组件页之一。

组件的视觉值全部来自 `--qsw-*` Design Token，不硬编码色值或尺寸；换肤与暗色模式见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。查询某组件的精确 Props/Events/Slots 也可用[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)的 `get_component_api` 工具动态读取 `types.ts`。

## 多端预览

页面右侧的预览窗已定位到本组件：iframe 加载 H5 预览应用的 `#/svg` 路由，与真机扫码看到的是同一套演示。工具栏可在手机（9:19.5）与平板（4:3）之间切换，也可收起预览、在新窗口打开或复制当前地址到手机查看。预览窗是本页局部引入的组件，样式与站点主题隔离——在预览里切换主题只影响 iframe，不改变本站外观。

## 核心特性

- **通用 SVG 图标容器** — 详见下方示例与 API 表。
- **支持三种数据源：**svg 标签字符串**（内联渲染** — 详见下方示例与 API 表。
- **可动态着色）** — 详见下方示例与 API 表。
- ****base64 数据 URI** 与**本地文件路径**（img 模式加载）** — 详见下方示例与 API 表。
- **演示主题** — 尺寸 / 语义色 / 自定义颜色 / base64 / 文件路径 / 多端预览，覆盖该组件的主要配置项组合。
- **三种源码形态** — Vue SFC 为权威实现；Tailwind 行内类与 CSS 类形态按覆盖情况提供，能力对齐但实现深度不同。
- **Token 驱动** — 样式只消费 `var(--qsw-*)`，由 `check-tokens.cjs` 在构建与 CI 中强制，覆盖变量即可换肤。
- **类型从包根导出** — `import type { SvgSize, SvgProps } from '@qsw/ui'`，无需深入组件目录。

## 使用场景

- 在业务页面中使用 `qsw-svg` 实现对应 UI 需求，入口见下方快速上手。
- 复制 Tailwind / CSS 形态源码到不使用 `@qsw/ui` 的项目，需自备对应 token 与原子类框架。
- 通过 MCP `get_component_api(component="Svg")` 让 AI 助手读取该组件的最新 API。
- 在 H5 预览应用 `@qsw/demo-h5` 中扫码查看该组件的真机效果，见[H5 预览应用](/projects/qswui/guide/04-h5-preview.html)。

## 快速上手

### 安装与引入

```bash
pnpm add @qsw/ui
```

```ts
import { QswSvg } from '@qsw/ui'
import '@qsw/ui/style.css'
```

或免安装复制源码：从 `packages/ui/src/components/Svg/` 取 Vue SFC，或从对应形态目录取 Tailwind / CSS 写法。

### 尺寸

```vue
<qsw-svg :src="star" size="sm" />
<qsw-svg :src="star" size="md" />
<qsw-svg :src="star" size="lg" />
<qsw-svg :src="star" size="32px" />
```

### 语义色

```vue
<qsw-svg :src="heart" color="primary" />
<qsw-svg :src="heart" color="success" />
<qsw-svg :src="heart" color="warning" />
<qsw-svg :src="heart" color="danger" />
<qsw-svg :src="heart" color="muted" />
```

### 自定义颜色

```vue
<qsw-svg :src="bell" color="#a855f7" />
<qsw-svg :src="bell" color="#eab308" />
<qsw-svg :src="bell" color="inherit" />
```

### base64 / 文件路径

```vue
<qsw-svg :src="dataUri" size="lg" />

<script setup lang="ts">
const dataUri = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%230080ff"><circle cx="12" cy="12" r="10"/></svg>'
</script>
```


> 说明：示例中的全角双花括号 `｛｛ 值 ｝｝` 表示 Vue 插值绑定值，用来避免文档构建期被当作模板占位符求值；实际编码时改写为对应的半角双花括号。

## 配置（API）

### Props

| 参数 | 说明 | 类型 | 可选值 | 默认值 |
|---|---|---|---|---|
| `src` | SVG 数据源：svg 标签字符串 / base64 / 文件路径 | `string` | — | `''` |
| `color` | 图标颜色：语义色名或任意 CSS 颜色值（仅内联模式生效） | `string` | `'primary' \| 'success' \| 'warning' \| 'danger' \| 'muted' \| 'inherit' \| CSS 颜色` | `''` |
| `size` | 图标尺寸：预设档位或自定义 CSS 长度 | `SvgSize \| string` | `'sm' \| 'md' \| 'lg' \| CSS 长度` | `'md'` |

### 类型定义

```ts
export type SvgSize = 'sm' | 'md' | 'lg'

export interface SvgProps {
  src?: string
  color?: string
  size?: SvgSize | string
}
```

使用类型：

```ts
import type { SvgProps, SvgSize } from '@qsw/ui'
```

## 三形态源码

| 形态 | 源码位置 | 覆盖情况 |
| --- | --- | --- |
| Vue SFC（权威） | `packages/ui/src/components/Svg/` | 有（`packages/ui/src/components/Svg/`） |
| Tailwind 行内类 | `packages/ui-components/Svg/Inline.vue` | 无（该组件未维护此形态） |
| CSS 类 | `packages/ui-components-css/Svg/CssClass.vue` + `index.css` | 无（该组件未维护此形态） |

形态覆盖并非 100%：MCP loader 遇到不存在的形态文件返回 `null`，`get_component_source` 会提示形态不可用。Vue SFC 是唯一全量覆盖的形态。

## 注意事项

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| `qsw-svg` 未渲染或样式缺失 | 是否引入 `@qsw/ui/style.css` | 入口引入一次全局样式，token 才会生效 |
| 某形态查询报错「形态不可用」 | 上表该形态的覆盖情况 | 改用 Vue SFC 形态，或从源码目录自行复制 |
| Props 类型导入失败 | `src/index.ts` 是否导出了该类型 | 从包根导入对应类型；未导出的需从组件目录深层 import |
| 文档示例与源码行为不一致 | `types.ts` 与 `docs-new/components/svg.md` | 源码是权威，文档是快照；冲突时以 `types.ts` 为准 |
| 组件数与本页编号不符 | 跑 `pnpm run check:sync` | 基准是 `src/index.ts` 的 `components` 数组，不是 readme |

<div class="faq">
  <div class="faq-item">
    <h4>Svg 图标有几种形态？能只复制一种吗？</h4>
    <p>可以。Vue SFC 是权威实现且全量覆盖；Tailwind 与 CSS 形态按上表覆盖情况提供，多为展示快照。只复制一种时需自行带上 `packages/ui/src/styles/index.scss` 的 token 定义，否则颜色与尺寸会退化为浏览器默认值。</p>
  </div>
  <div class="faq-item">
    <h4>怎么拿到 Svg 图标最新的 Props 定义？</h4>
    <p>三条通道：从包根导入 <code>SvgSize</code> 类型、读 <code>docs-new/components/svg.md</code> 的 API 表、或用 MCP <code>get_component_api(component="Svg")</code> 动态读取 <code>types.ts</code>。三者中类型定义随构建产出，最可靠。</p>
  </div>
  <div class="faq-item">
    <h4>示例里的全角双花括号是什么？</h4>
    <p>那是文档为规避构建期插值求值而使用的书写形式，表示「此处绑定一个响应式值」。实际写 Vue 模板时改成半角双花括号即可，组件行为不变。</p>
  </div>
</div>

组件清单见[组件使用](/projects/qswui/guide/02-using-components.html)；API 通用约定见[组件 API 参考](/projects/qswui/reference/01-component-api.html)；Token 默认值见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。

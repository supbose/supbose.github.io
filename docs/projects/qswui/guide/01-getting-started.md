---
layout: DocLayout
sidebar: false
title: '01 安装与引入'
tagline: '从 npm 安装或免安装复制源码，到首个组件正确渲染的完整路径'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vue 3 + Vite + pnpm/npm'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 提供两条使用路线：**安装 `@qingshu/ui` 组件库**（推荐，拿 ESM/CJS 双格式产物与类型声明）和**免安装复制组件源码**（把 Vue SFC 复制进业务项目；旧版 Tailwind / CSS 快照目录已删除）。本篇讲清两条路线的步骤、前置条件与首个组件的冒烟验证；组件能力清单见[组件使用](/projects/qswui/guide/02-using-components.html)，发布与产物细节见[构建与发布](/projects/qswui/deploy/01-build-and-publish.html)。

`@qingshu/ui` 的可发布产物在 `packages/ui/dist/`，随包发布的文件由 `package.json` 的 `files: ["dist"]` 限定；组件库把 Vue 列为 peerDependency（`^3.3.0`）并在 Vite 构建时 external，因此业务项目的 Vue 版本决定运行时版本，不会被重复打包。

## 核心特性

- **双格式产物** — 构建产出 `index.js`（ESM）与 `index.cjs`（CJS），`exports` 按 `import`/`require` 分流，适配不同模块体系。
- **类型完备** — `vue-tsc --emitDeclarationOnly` 产出 `.d.ts`，组件 Props 等类型从包根导出（如 `import type { ButtonProps } from '@qingshu/ui'`）。
- **一次全局样式** — `style.css` 是唯一样式入口，`cssCodeSplit: false` 把所有组件样式合并，引入一次即可，无需按组件引 CSS。
- **Vue 不重复打包** — Vue 为 peer 且被 external，消费者需自行安装 Vue ≥ 3.3。
- **源码可复制** — 除安装包外，组件的 Vue SFC 源码可直接复制使用；需自备 token，旧版 Tailwind / CSS 快照目录已删除。
- **副作用声明** — `sideEffects: ["**/*.css", "**/*.scss"]`，便于打包器对 JS 做 tree-shaking 同时保留样式。

## 使用场景

- **标准 Vue 3 项目**：用包管理器安装 `@qingshu/ui`，按需引入组件 + 全局引一次样式，适合绝大多数业务项目。
- **已有 Tailwind/UnoCSS 的项目**：复制 `packages/ui-components`（tailwind 形态 `Inline.vue`）或 `packages/ui-components-css`（css 形态）的组件源码，接入现有原子类体系。
- **无构建工具的静态页**：从 CSS 形态复制 HTML 片段与 `index.css`，纯 DOM 即可渲染，无需 JS。
- **需要定制主题**：安装组件库后覆盖 `--qsw-*` token，见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。

## 快速上手

### 前置条件

- 业务项目为 Vue 3，版本 ≥ 3.3（组件库 peerDependency `^3.3.0`；仓库自身用 3.5.13 开发）。
- Node.js ≥ 18、包管理器 pnpm（仓库用 pnpm workspace，npm/yarn 亦可消费发布后的 `@qingshu/ui`）。

### 路线 A：安装组件库

```bash
# 在业务项目根目录执行
pnpm add @qingshu/ui
# 或：npm install @qingshu/ui / yarn add @qingshu/ui
```

验证：`node_modules/@qingshu/ui/dist/` 下存在 `index.js`、`index.cjs`、`style.css`、`index.d.ts` 四个文件。

在应用入口引入一次全局样式：

```js
// main.ts（或 main.js）
import { createApp } from 'vue'
import App from './App.vue'
import '@qingshu/ui/style.css' // 唯一样式入口，引入一次即可

createApp(App).mount('#app')
```

验证：应用加载后页面无任何 404（样式请求成功），且 `--qsw-primary` 计算值为默认 `#0080ff`。

### 按需引入单个组件

```vue
<!-- 任意 .vue 组件 -->
<script setup lang="ts">
import { QswButton, QswAlert } from '@qingshu/ui'
</script>

<template>
  <QswButton>按钮</QswButton>
  <QswAlert type="success">成功提示</QswAlert>
</template>
```

验证：页面渲染出按钮与绿色提示条，元素 class 带 `qsw-` 前缀（如 `qsw-btn`）。Props 类型可直接从包根导入：

```ts
import type { ButtonProps, ButtonVariant } from '@qingshu/ui'
```

### 全局注册（可选）

```ts
// main.ts
import { QswUI } from '@qingshu/ui'
import '@qingshu/ui/style.css'

createApp(App).use(QswUI).mount('#app')
```

`QswUI` 是实现了 `install(app)` 的 Vue Plugin，内部遍历 `components` 数组逐个注册。验证：模板可直接用 `<qsw-button>` 等标签而无需逐个 import。

### 路线 B：免安装复制源码

三种形态任选其一（能力相同、写法不同）：

| 形态 | 源码位置 | 适用项目 | 引入方式 |
| --- | --- | --- | --- |
| Vue SFC | `packages/ui/src/components/<组件>/` | 任意 Vue 3 项目，想要最完整能力 | 复制组件目录（含 `.vue`/`types.ts`/`.scss`） |
| Tailwind 行内类 | `packages/ui-components/<组件>/Inline.vue` | 已配置 Tailwind 或 UnoCSS | 复制 HTML 片段，确保 primary 色已配置 |
| CSS 类 | `packages/ui-components-css/<组件>/CssClass.vue` + `index.css` | 无原子类框架、纯 DOM 页面 | 复制 HTML + 对应 CSS |

Tailwind 形态需在业务项目配置 `primary` 主题色，例如：

```js
// tailwind.config.js
module.exports = {
  theme: { extend: { colors: { primary: '#000000' } } },
}
```

验证：复制后用浏览器打开页面，组件显示正确且原子类命中（可在 DevTools 看到 `text-primary` 等类生效）。

## 配置

组件库本身无运行时配置项；需要定制的视觉值全部通过 CSS 变量完成。安装/引入阶段的相关约定如下。

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| Vue peer 版本 | `^3.3.0` | 消费者必须提供，低于 3.3 会收到 peer 警告 |
| 样式入口 | `@qingshu/ui/style.css` | 全局引入一次；`sideEffects` 声明保留 CSS |
| ESM 入口 | `@qingshu/ui`（`exports.import`） | 指向 `dist/index.js` |
| CJS 入口 | `@qingshu/ui`（`exports.require`） | 指向 `dist/index.cjs` |
| 类型入口 | `@qingshu/ui`（`exports.types`） | 指向 `dist/index.d.ts` |
| 主题主色 | `--qsw-primary: #0080ff` | 在业务 CSS 覆盖即可换肤 |

各形态入口对照：

| 使用方式 | 入口 | 是否需构建 |
| --- | --- | --- |
| npm 组件库 | `import { QswButton } from '@qingshu/ui'` | 是（Vite/Webpack 等） |
| Vue 源码 | 复制 `packages/ui/src/components/Button` | 是（需编译 SFC） |
| Tailwind 源码 | 复制 `packages/ui-components/Button/Inline.vue` | 否（纯 HTML + 原子类，但需 Tailwind 运行时/构建） |
| CSS 源码 | 复制 `packages/ui-components-css/Button/` | 否 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 组件无样式 | 是否已 `import '@qingshu/ui/style.css'` | 样式必须全局引入一次，按需引入组件不会自动带 CSS |
| peer 依赖警告 | 业务项目 Vue 版本 | 需 ≥ 3.3；版本过低升级 Vue 或评估兼容性 |
| `exports` 解析失败 | 打包器是否支持 `exports` 字段 | 老打包器可能不认 `exports`，改用明确路径 `dist/index.js` |
| Tailwind 形态颜色不生效 | `primary` 色是否配置 | 见上方 `tailwind.config.js`，UnoCSS 同理配 `theme.colors.primary` |

<div class="faq">
  <div class="faq-item">
    <h4>全局样式只引一次，会不会把没用的组件样式也打进产物？</h4>
    <p>会——<code>style.css</code> 是合并后的完整样式（<code>cssCodeSplit: false</code>），体量小且换来「引一次就全可用」；组件库定位轻量，这个取舍是有意的。真正要极致体积时可改用 CSS 形态按需复制。</p>
  </div>
  <div class="faq-item">
    <h4>能同时用安装方式和复制源码方式吗？</h4>
    <p>技术上可以，但不建议混用——容易出现 class 前缀冲突或样式重复。选一条路线走到底：要么统一用 <code>@qingshu/ui</code>，要么统一复制某一形态源码。</p>
  </div>
  <div class="faq-item">
    <h4>组件库需要后端服务吗？</h4>
    <p>不需要。所有产物是静态文件，运行时无服务、无端口、无数据库；MCP 服务器是另一回事，仅在你主动接入 AI 工具时本地启动。</p>
  </div>
</div>

更多能力见[组件使用](/projects/qswui/guide/02-using-components.html)；要接入 AI 查询见[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)。

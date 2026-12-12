---
layout: DocLayout
sidebar: false
title: '01 架构与数据流'
tagline: 'workspace 构建单元、Vue SFC 组件与文档/H5/MCP 派生链路'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'pnpm workspace + Vue 3 + Vite'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 是一个 pnpm workspace 单仓多包工程：以 `@qingshu/ui` 组件库为权威源码，派生出组件文档站、H5 预览应用与 MCP 查询服务三消费端。本篇讲清各构建单元的职责、Vue SFC 组件的形态、源码到产物到消费端的数据流，以及把各单元粘合起来的校验脚本。这是理解整个仓库的入口，改动前先读本篇可避免破坏下游。

## 核心特性

- **单一权威源码** — `packages/ui/src/` 是组件的唯一权威实现，三消费端都从它派生。
- **workspace 协作** — pnpm workspace 管理 7 个包，H5 以 `workspace:*` 依赖组件库。
- **单一形态** — 42 个组件均为 Vue SFC，可直接复制源码；旧版 Tailwind / CSS 快照目录已删除。
- **三消费端** — 文档站（docs-new）、H5 预览、MCP 服务器（发布模式读内嵌数据、开发模式读源码）都围绕同一套源码。
- **两条校验粘合** — `check-tokens`（样式合规）+ `check-component-sync`（三处一致）。
- **聚合构建** — `build:site` 按依赖顺序串起校验 → 组件库 → H5 → 文档站。

## 使用场景

- **新增组件**：理解要动哪些位置（源码 + 形态 + 文档 + 演示 + 导出）。
- **改主题**：理解 token 定义在哪、如何流到组件与三套主题。
- **接 MCP**：理解服务器如何扫描源码回答问题。
- **排查构建问题**：理解构建顺序，定位是哪一环失败。

## 快速上手

### workspace 包结构

`pnpm-workspace.yaml` 声明 `packages/*`，包含 7 个包：

| 包 | 目录 | 角色 | 可发布 |
| --- | --- | --- | --- |
| `tailuno-components` | 根 | 编排脚本、两套文档站、校验 | 否 |
| `@qingshu/ui` | packages/ui | 42 组件权威实现 + token | 是（`0.1.0`） |
| `@tailuno/ui-components` | packages/ui-components | Tailwind 形态快照 | 否（0.0.2） |
| `@tailuno/ui-components-css` | packages/ui-components-css | CSS 形态快照 | 否（0.0.2） |
| `@qingshu/demo-h5` | packages/demo-h5 | H5 预览应用 | 否（private） |
| `@qingshu/ui-mcp-server` | packages/ui-mcp-server | MCP 查询服务 | 是（`0.1.0`） |
| `@tailuno/markdown-it-demo-plugin` / `@tailuno/scripts` | packages/* | 文档演示插件 / 辅助脚本 | 否（0.0.2） |

### 组件目录结构

每个组件在 `packages/ui/src/components/<组件>/` 下有四个文件：

| 文件 | 职责 |
| --- | --- |
| `<kebab>.vue` | Vue SFC 实现（含 defineProps/defineEmits） |
| `types.ts` | Props/Events/联合类型定义 |
| `<kebab>.scss` | 组件样式（只消费 `var(--qsw-*)`） |
| `index.ts` | 组件导出 |

`src/index.ts` 统一 import 全部组件，导出组件与类型，并定义 `QswUI` 插件：`const components = [QswAlert, ..., QswVote]`（42 个）+ `install(app)` 遍历注册。

### 数据流

```text
源码 packages/ui/src/
  ├─ components/<C>/*.vue ──vite lib──▶ dist/index.js|index.cjs
  ├─ components/<C>/types.ts ─vue-tsc─▶ dist/*.d.ts
  ├─ styles/*.scss ─────────vite─────▶ dist/style.css
  └─ src/index.ts（components 数组 = 唯一基准）
        │
        ├─▶ check-component-sync ─▶ 校验 docs-new 组件页 + H5 演示/路由
        ├─▶ docs-new/（VitePress）──▶ dist-docs-new/
        ├─▶ demo-h5 ─▶ dist-h5 ─▶ sync-to-docs ─▶ docs-new/public/demo/
        └─▶ ui-mcp-server（发布模式内嵌 metadata / 开发模式读源码）──▶ 7 个查询工具
```

关键链路：

1. **构建链**：`check-tokens` → `vite build`（JS/CSS）→ `vue-tsc`（类型）→ `clean-dts`。
2. **一致性链**：`src/index.ts` 的 components 数组 → `check-component-sync.cjs` → 比对 docs-new 组件页、H5 路由 key + 白名单、`demos/*Demo.vue`。
3. **预览链**：H5 构建 → `sync-to-docs.cjs` → `docs-new/public/demo/` → 文档站 MobilePreview 内嵌。
4. **MCP 链**：`tryFindProjectRoot()` 定位根目录 → 命中则 `buildComponentsData()` 实时读源码，否则 `loadEmbeddedData()` 读内嵌 metadata → `registerTools()` 注册 7 工具 → stdio 返回。

### 主题子系统

| 文件 | 职责 |
| --- | --- |
| `styles/index.scss` | `:root` 74 token + `@use` 汇总 |
| `styles/_dark.scss` | `qsw-dark-tokens` mixin，暗色覆盖 |
| `styles/_seasons.scss` | 12 季节色板 + 护眼暖色 |
| `styles/_tokens.scss` | 编译期 mixin（边框透明度等） |
| `composables/useDark.ts` | light/dark/auto 三态 + 局部换肤 |

组件样式只引用变量，编译期加工调用 mixin；`check-tokens.cjs` 保证这条纪律。详见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。

### 扩展一个新组件

1. 在 `packages/ui/src/components/<新组件>/` 建 `.vue` / `types.ts` / `.scss` / `index.ts`。
2. 在 `src/index.ts` import、export 组件与类型，并加入 `components` 数组。
3. （可选）补 `ui-components/<组件>/Inline.vue`（tailwind 形态）与 `ui-components-css/<组件>/`（css 形态）。
4. 在 `docs-new/components/<组件>.md` 写文档，并更新 `config.mts` 侧边栏与 `components/index.md` 清单。
5. 在 `packages/demo-h5/src/demos/<组件>Demo.vue` 写演示，并更新 `App.vue` 路由 key 与 `readHash` 白名单。
6. 跑 `pnpm run check:sync` + `lint:tokens` + `types`，全过后构建。

漏掉第 2/4/5 步任一，`check:sync` 会以退出码 1 失败（CI 拦截）。

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| workspace | `packages/*` | pnpm-workspace.yaml |
| 组件权威目录 | `packages/ui/src/components` | 42 组件 |
| 组件基准数组 | `src/index.ts` 的 `components` | 唯一计数与一致性基准 |
| 组件前缀 | `Qsw` / `qsw-` | PascalCase / 标签 |
| 校验脚本 | `check-tokens.cjs`、`check-component-sync.cjs` | 样式 + 三处一致 |
| 聚合命令 | `build:site` | 校验 → 库 → H5 → 文档站 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 新增组件被 check:sync 拦 | 是否漏文档/演示/路由 | 三处缺一不可 |
| 组件样式被 lint 拦 | 是否硬编码视觉值 | 用 var(--qsw-*) 或 mixin |
| H5 预览是旧版 | workspace 产物是否重建 | 改组件后先 build @qingshu/ui |
| MCP 查不到新组件 | 运行模式与包版本 | 发布模式数据定格于发包时，需新版本；开发模式启动时读取，需重启 |

<div class="faq">
  <div class="faq-item">
    <h4>还提供 Tailwind / CSS 形态吗？</h4>
    <p>不提供。旧版两个快照目录（<code>ui-components</code>、<code>ui-components-css</code>）已从源码删除，现在只有 Vue SFC 一种形态，由 <code>check-component-sync</code> 保证组件清单一致。需要 Tailwind 写法时复制 Vue SFC 模板自行改造。</p>
  </div>
  <div class="faq-item">
    <h4>MCP 服务器怎么取组件数据？</h4>
    <p>现在是双模式：发布模式把构建时提取的数据内嵌进 npm 包，npx 零配置、无需仓库；开发模式仍动态读源码，改完重启即生效。详见[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)。</p>
  </div>
  <div class="faq-item">
    <h4>老站 docs 在这个架构里是什么位置？</h4>
    <p>历史遗留，保留供对照，不参与 <code>build:site</code> 与当前数据流。新功能只进 docs-new。</p>
  </div>
</div>

校验细节见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)；构建见[构建与发布](/projects/qswui/deploy/01-build-and-publish.html)。

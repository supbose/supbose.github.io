---
layout: DocLayout
sidebar: false
title: '01 构建与发布'
tagline: '@qingshu/ui library 构建链、产物清单与 npm 发布配置'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vite library mode + vue-tsc + npm'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

`@qingshu/ui` 是可 npm 发布的 Vue 3 组件库，构建在 `packages/ui/` 下完成：Vite library 模式产出 ESM/CJS 双格式 JS 与合并的 `style.css`，`vue-tsc` 产出 `.d.ts` 类型声明，`clean-dts.cjs` 清理产物。本篇讲清构建命令链、产物清单、`package.json` 的发布字段（`files`/`exports`/`sideEffects`/`peerDependencies`）与发布要点。文档站与预览站的部署另见[文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html)。

构建链前置 `check-tokens.cjs`——token 合规是构建的第一道门禁，失败则不继续。组件库版本 `0.1.0`（`packages/ui/package.json`），与仓库整体版本 `0.0.24-beta.1` 独立。

## 核心特性

- **四步构建链** — `check-tokens`（token 合规）→ `vite build`（JS/CSS）→ `vue-tsc --emitDeclarationOnly`（类型）→ `clean-dts`（清理）。
- **双格式产物** — ESM `index.js` 与 CJS `index.cjs`，`exports` 按 import/require 分流。
- **单文件样式** — `cssCodeSplit: false`，全部组件样式合并为 `style.css`。
- **类型声明** — `.d.ts` 由 vue-tsc 产出，`exports.types` 指向 `index.d.ts`。
- **Vue external** — Vue 不打包进产物（vite `external: ['vue']`），由消费者提供（peer `^3.3.0`）。
- **发布白名单** — `files: ["dist"]`，只发布构建产物。
- **副作用声明** — `sideEffects` 列出 CSS/SCSS，保留样式同时允许 JS tree-shaking。

## 使用场景

- **本地验证构建**：改组件后跑 `pnpm --filter @qingshu/ui build`，确认四步全过。
- **产出发布包**：`dist/` 即待发布内容，版本由 `package.json` 决定。
- **排查构建失败**：token 违规 / 类型错误 / 产物缺失时按构建链定位。

## 快速上手

### 前置条件

- Node.js ≥ 18、pnpm；`pnpm install` 已完成。
- 组件样式已符合 token 合规（否则第一步就失败）。

### 执行构建

```bash
# 仓库根执行
pnpm --filter @qingshu/ui build
# 实际命令：node scripts/check-tokens.cjs && vite build && vue-tsc --emitDeclarationOnly --declaration --outDir dist && node scripts/clean-dts.cjs
```

验证：`packages/ui/dist/` 下出现 `index.js`、`index.cjs`、`style.css`、`index.d.ts`。四步任一失败会中断后续步骤。

### 产物清单

| 产物 | 来源步骤 | 说明 |
| --- | --- | --- |
| `dist/index.js` | vite build（ESM） | `formats: ['es','cjs']` 中的 es，fileName 规则返回 index.js |
| `dist/index.cjs` | vite build（CJS） | CommonJS 入口，供 require 使用 |
| `dist/style.css` | vite build（CSS） | `assetFileNames` 把 css 统一命名为 style.css |
| `dist/*.d.ts` | vue-tsc | 组件与类型声明，经 clean-dts 清理 |

### 发布配置字段

| 字段 | 值 | 作用 |
| --- | --- | --- |
| `name` | `@qingshu/ui` | 包名 |
| `version` | `0.1.0` | 组件库独立版本 |
| `main` | `./dist/index.cjs` | CommonJS 入口 |
| `module` | `./dist/index.js` | ESM 入口 |
| `types` | `./dist/index.d.ts` | 类型入口 |
| `exports` | `.` 下 types/import/require + `./style.css` | 现代解析，分流四种入口 |
| `files` | `["dist"]` | 发布白名单 |
| `sideEffects` | `["**/*.css","**/*.scss"]` | 保留样式、允许 JS tree-shaking |
| `peerDependencies` | `vue: ^3.3.0` | Vue 由消费者提供 |
| `license` | MIT | 许可 |

### Vite library 关键配置

```ts
build: {
  outDir: 'dist',
  emptyOutDir: true,
  cssCodeSplit: false,
  lib: {
    entry: 'src/index.ts',
    name: 'QswUI',
    formats: ['es', 'cjs'],
    fileName: (f) => f === 'es' ? 'index.js' : 'index.cjs',
  },
  rollupOptions: {
    external: ['vue'],
    output: {
      globals: { vue: 'Vue' },
      exports: 'named',
      assetFileNames: (i) => i.name?.endsWith('.css') ? 'style.css' : 'assets/[name][extname]',
    },
  },
}
```

### 发布要点

1. 更新 `packages/ui/package.json` 的 `version`（当前 `0.1.0`），遵循语义化版本。
2. 跑 `pnpm --filter @qingshu/ui build`，确认产物完整。
3. 检查 `npm pack --dry-run`（在 `packages/ui/` 下）确认只含 `dist/`。
4. 发布到 registry：`pnpm --filter @qingshu/ui publish`（需 npm 登录与权限）。
5. 消费者按[安装与引入](/projects/qswui/guide/01-getting-started.html)安装验证。

## 配置

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 构建输出 | `packages/ui/dist` | `emptyOutDir: true`，每次清空 |
| CSS 拆分 | 关闭（`cssCodeSplit: false`） | 合并为单 style.css |
| 全局名 | `QswUI` | UMD 场景的全局变量名（当前未产出 UMD） |
| externals | `vue` | 不打包 Vue |
| 发布范围 | `dist` | files 白名单 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| build 第一步就失败 | token 合规 | `check-tokens.cjs` 拦在 vite build 之前，先修硬编码视觉值 |
| 产物没有 .d.ts | vue-tsc 步骤 | 确认 `vue-tsc` 执行成功、`clean-dts.cjs` 未误删 |
| 消费者报 exports 解析失败 | 打包器对 exports 的支持 | 老工具可回退到 `main`/`module` 或直接路径 |
| 发布包含多余文件 | `files` 字段 | 仅 `dist`，源码不发布 |
| 组件库版本与文档版本混淆 | 两个 package.json | 发布看 `packages/ui`，仓库整体版本看根 `package.json` |

<div class="faq">
  <div class="faq-item">
    <h4>为什么 Vue 是 peerDependency 而不是直接依赖？</h4>
    <p>避免组件库打包一份 Vue 导致消费者出现两份 Vue 实例（响应式失效等）。Vite 构建时 external 掉 Vue，消费者 <code>pnpm add vue @qingshu/ui</code> 各装一份共享。</p>
  </div>
  <div class="faq-item">
    <h4>0.1.0（库）和 0.0.24-beta.1（仓库）发布时写哪个？</h4>
    <p>npm 发布的是 <code>@qingshu/ui</code>，版本取 <code>packages/ui/package.json</code> 的 <code>0.1.0</code>；仓库根的 <code>0.0.24-beta.1</code> 是文档站/CHANGELOG 整体版本，不随组件库发布。</p>
  </div>
  <div class="faq-item">
    <h4>每次发布都要跑整站 build:site 吗？</h4>
    <p>不必。只发布组件库时跑 <code>pnpm --filter @qingshu/ui build</code> 即可；<code>build:site</code> 是文档站/H5 一起出的聚合命令，用于整站部署。</p>
  </div>
</div>

部署整站见[文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html)；升级回滚见[升级与回滚](/projects/qswui/deploy/03-upgrade-and-rollback.html)。

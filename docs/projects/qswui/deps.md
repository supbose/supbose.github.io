---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: 'Qsw UI 各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
---

本页按构建单元登记 Qsw UI 的直接依赖，版本取自仓库根 `pnpm-lock.yaml` 的锁定项（形如 `vue@3.5.13`），声明范围取自各 `package.json`。协议（SPDX）按各库公开许可填写，未在仓库内逐字核对许可证文件处标注「以包内 LICENSE 为准」；`packages/ui`、`ui-components`、`ui-components-css`、`markdown-it-demo-plugin`、`scripts` 五个包自身无声明依赖（`@qingshu/ui` 的 Vue 是 peerDependency），故不单列依赖表。

口径：workspace 内部包（`@qingshu/ui`、`@qingshu/demo-h5` 等）不算第三方依赖，但在「内部依赖」小节列出调用关系。传递依赖数量大，仅列需重点关注的许可风险与版本冲突点。

## 根工程 tailuno-components

根 `package.json` 聚合文档站与构建工具链，`version: 0.0.24-beta.1`。

### 直接依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| `vitepress` | `^2.0.0-alpha.2` / 2.0.0-alpha.2 | MIT | 两套组件文档站的静态站生成器（docs 与 docs-new） |
| `tailwindcss` | `^3.4.17` / 3.4.17 | MIT | 原子化 CSS 框架，Tailwind 形态组件与老站样式基础 |
| `unocss` | `^66.0.0` / 66.0.0 | MIT | 按需原子化 CSS 引擎，与 Tailwind 二选一均可消费组件 |
| `postcss` | `^8.5.3` / 8.5.3 | MIT | CSS 变换管线，Tailwind/Autoprefixer 的宿主 |
| `autoprefixer` | `^10.4.20` / 10.4.20 | MIT | 自动补全 CSS 浏览器前缀 |
| `glob` | `^11.0.1` / 11.0.1 | ISC | 构建脚本中批量匹配组件/文档文件 |
| `unplugin-auto-import` | `^19.1.0` | MIT | 文档站 Vue API 自动导入 |
| `unplugin-vue-components` | `^28.4.0` | MIT | 文档站组件自动注册 |

### 开发依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| `eslint` | `^9.21.0` / 9.21.0 | MIT | 代码规范检查（`pnpm run lint`） |
| `@antfu/eslint-config` | `^4.6.0` | MIT | Anthony Fu 的 ESLint 共享配置 |
| `@eslint/eslintrc` | `^3.3.7` | MIT | ESLint 9 兼容层 |
| `eslint-plugin-format` | `^1.0.1` | MIT | 格式化规则插件 |
| `eslint-plugin-tailwindcss` | `^3.18.0` | MIT | Tailwind 类名排序与合法性检查 |
| `typescript` | `^5.7.3` / 5.7.3 | Apache-2.0 | 全局 TS 工具链 |
| `shiki` | `^3.0.0` / 3.0.0（另并存 2.4.2） | MIT | 文档代码高亮 |
| `markdown-it-container` | `^4.0.0` / 4.0.0 | MIT | 自定义 Markdown 容器（演示块等） |
| `vitepress-demo-plugin` | `^1.2.3` / 1.2.3 | MIT | 文档内 Vue 示例渲染插件 |
| `qrcode` | `^1.5.4` / 1.5.4 | MIT | H5 预览二维码生成 |
| `@types/node` | `^22.13.5` | MIT | Node 类型定义 |
| `@types/markdown-it` | `^14.1.2` | MIT | markdown-it 类型定义 |
| `@types/markdown-it-container` | `^2.0.10` | MIT | 容器插件类型定义 |
| `@types/qrcode` | `^1.5.6` | MIT | qrcode 类型定义 |

## @qingshu/ui（组件库，可发布）

发布包本身 `dependencies` 为空，仅声明 Vue 为 peer；下列是构建/类型产出所需开发依赖。

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| `vue`（peerDependency） | `^3.3.0`（消费者提供） | MIT | 组件库的宿主框架，不打包进产物（vite `external: ['vue']`） |
| `vite` | `^6.1.1` / 6.1.1 | MIT | library 模式构建，产出 ESM/CJS 与合并的 `style.css` |
| `@vitejs/plugin-vue` | `^5.2.1` | MIT | Vite 的 Vue SFC 编译插件 |
| `vue-tsc` | `^2.2.0` / 2.2.12 | MIT | 生成 `.d.ts` 声明并做类型检查 |
| `sass` | `^1.108.2` / 1.108.2 | MIT | 编译 `src/styles/*.scss` token 体系 |
| `typescript` | `^5.7.3` / 5.7.3 | Apache-2.0 | TS 编译基础 |
| `vue`（devDependency） | `^3.5.13` / 3.5.13 | MIT | 本地开发与类型产出时的 Vue 版本 |

## @qingshu/ui-mcp-server（MCP 服务器）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| `@modelcontextprotocol/sdk` | `^1.0.4` | MIT | MCP 协议实现：`McpServer`、`StdioServerTransport`，承载 7 个工具 |
| `zod` | `^3.24.2` / 3.25.76 | MIT | 工具入参 schema 定义与校验 |
| `typescript` | `^5.7.3` / 5.7.3 | Apache-2.0 | `tsc` 构建到 `dist/` |
| `@types/node` | `^22.13.5` | MIT | Node 类型定义 |

## @qingshu/demo-h5（H5 预览应用）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| `vue` | `^3.5.13` / 3.5.13 | MIT | 预览应用框架 |
| `vite` | `^6.1.1` / 6.1.1 | MIT | 应用构建，`emptyOutDir` 产出 `dist-h5` |
| `@vitejs/plugin-vue` | `^5.2.1` | MIT | Vue SFC 编译 |
| `sass` | `^1.108.2` / 1.108.2 | MIT | 预览样式编译 |
| `typescript` | `^5.7.3` / 5.7.3 | Apache-2.0 | 类型检查 |
| `vue-tsc` | `^2.2.0` / 2.2.12 | MIT | Vue 类型检查 |

## 其他包

`@tailuno/ui-components`、`@tailuno/ui-components-css`（均 `0.0.2`）、`@tailuno/markdown-it-demo-plugin`（`0.0.2`）、`@tailuno/scripts`（`0.0.2`）在其 `package.json` 中未声明 dependencies / devDependencies / peerDependencies，源码以 `.vue` / `.css` / 脚本形态随仓库分发，构建时由根工程的工具链统一处理。

## 内部依赖（workspace）

| 消费方 | 依赖 | 形式 | 说明 |
| --- | --- | --- | --- |
| `@qingshu/demo-h5` | `@qingshu/ui` | `workspace:*` | 预览应用直接引用本地组件库源码产物 |
| 根工程 → `@qingshu/ui` | 本包 | pnpm `--filter` | `build:site` 先构建组件库再构建预览与文档 |
| `@qingshu/ui-mcp-server` | 独立 npm 包 `0.1.0` | 发布模式内嵌数据 / 开发模式读文件 | 发布模式读包内 `dist/metadata.json`；开发模式按 `QSW_UI_ROOT` 或自动查找根目录读 `packages/ui`、`docs-new` |

## 关键传递依赖与许可风险

- **shiki 双版本并存**：锁文件同时存在 `shiki@2.4.2` 与 `shiki@3.0.0`，前者为 vitepress alpha 的传递依赖，后者为根工程直接声明；两者均 MIT，但体积与高亮 API 有差异，升级 VitePress 时需留意冲突。
- **glob 双版本**：`glob@10.4.5`（工具链传递）与 `glob@11.0.1`（根声明）并存，均 ISC。
- **vitepress 处于 alpha**：`2.0.0-alpha.2` 为预发布版本，其传递依赖（Algolia 搜索客户端等）随 alpha 变动，锁定文件是唯一可复现依据。
- **许可证核对**：上表协议来自各库公开许可与生态惯例，`pnpm-lock.yaml` 不含 SPDX 字段，发布前应以各包 `node_modules/<pkg>/LICENSE` 逐字复核；本项目源码自身在 `readme.md` 与各包 `package.json` 标注 MIT。

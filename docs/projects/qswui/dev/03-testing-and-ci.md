---
layout: DocLayout
sidebar: false
title: '03 测试与 CI'
tagline: 'MCP test.mjs、npm 发布流水线与本地复现命令'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'GitHub Actions + Node.js test + vue-tsc'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 的验证体系分本地与 CI 两层：本地有 MCP 服务器的功能测试（`test.mjs`）与类型/token/一致性检查；CI 有质量门禁与构建部署工作流，另有 `.cnb.yml` 的 web 手动 npm 发布流水线（`@qingshu/ui` 与 `@qingshu/ui-mcp-server`）。本篇汇总测试文件、CI 阶段、门禁项与本地复现命令，让改动在提交前就能按 CI 标准自检。校验脚本原理见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

## 核心特性

- **MCP 功能测试** — `packages/ui-mcp-server/test.mjs` 验证工具注册与查询行为。
- **两条工作流** — ui-token-check（门禁：token + 一致性 + 类型）、gh-pages（构建 + 部署）。
- **三道门禁** — token 合规、三处一致性、类型检查，本地命令与 CI 一一对应。
- **Node 20 环境** — CI 里 ui-token-check 指定 node-version 20；gh-pages 全局装 pnpm。
- **锁文件安装差异** — ui-token-check 用 `pnpm install --no-frozen-lockfile`，gh-pages 用 `pnpm install`。
- **构建即部署** — gh-pages 跑 `build:site` 后部署，构建失败不发布。

## 使用场景

- **提交前自检**：按 CI 门禁顺序本地跑一遍。
- **MCP 改动后**：跑 `test.mjs` 验证 7 工具行为。
- **CI 失败排查**：对照工作流步骤定位是哪道门禁挂了。

## 快速上手

### 本地自检命令（对应 CI）

```bash
# 仓库根执行，顺序与 ui-token-check 门禁一致
pnpm install --no-frozen-lockfile
pnpm --filter @qingshu/ui lint:tokens   # 门禁 1：token 合规
pnpm run check:sync                  # 门禁 2：三处一致性
pnpm --filter @qingshu/ui types          # 门禁 3：类型检查
```

验证：三项退出码 0。与 CI 用同一套命令，本地过则 CI 基本过。

### 本地启动权威文档站（docs-new）

本站（homepage 的 qswui 文档包）只是静态参考；**可交互示例与真机预览在 qsw/ui 仓库的 `docs-new/` 文档站**。维护时若要核对某个组件的实时效果，在本地启动它：

```bash
# 在 qsw/ui 仓库根执行
pnpm run docs:new:dev       # = vitepress dev docs-new
```

VitePress 默认从 5173 起按顺序占用空闲端口，本机当前实例落在 **5174**（进程为 `vitepress dev docs-new`，仅监听 IPv6 `::1`）。因此本地访问地址是 `http://localhost:5174/`，组件页如 `http://localhost:5174/components/alert`，H5 演示在 `http://localhost:5174/demo/index.html`。端口不固定——若 5173 被占用会顺延，以终端实际输出为准。

核对要点：

| 项 | 本地 dev 地址 | 说明 |
| --- | --- | --- |
| 组件文档 | `/components/<slug>` | 每个组件页含真实渲染的示例块与右侧预览窗 |
| 组件源码 | `/components/<slug>.md` | 直接读 md 源文件，验证文档内容 |
| H5 演示 | `/demo/index.html` | `@qingshu/demo-h5` 构建产物，随文档站发布 |
| 构建产物 | `pnpm run docs:new:build` | 输出到 `dist-docs-new/`，用于部署到 GitHub Pages |

dev server 对不存在的路由也会返回 200（SPA 回退），所以判断页面是否存在要看实际渲染内容或 md 源文件，不能只看 HTTP 状态码。本地地址仅用于开发核对，不写进对外组件页外链——对外统一用官方站点 `https://ui.qsw.us.ci/`。

### MCP 功能测试

```bash
# 仓库根执行
node packages/ui-mcp-server/test.mjs
```

`test.mjs` 覆盖 7 个工具注册与查询（含 `list_components` / `get_component_api` / `get_component_docs` / `get_component_examples` 等），以 `QSW_UI_ROOT=../..` 在仓库内跑开发模式。验证：测试脚本退出码 0、无断言失败。

### 类型检查范围

`pnpm --filter @qingshu/ui types` 执行 `vue-tsc --noEmit`，覆盖 `packages/ui` 全部 Vue/TS 源码。构建时还有一次 `vue-tsc --emitDeclarationOnly` 产出 `.d.ts`，两者共用类型规则。

### CI 工作流

**ui-token-check.yml**（`name: UI Token Compliance`）：

| 步骤 | 命令 | 说明 |
| --- | --- | --- |
| 环境 | `node-version: 20` | 固定 Node 20 |
| 安装 pnpm | `npm install --global pnpm` | — |
| 安装依赖 | `pnpm install --no-frozen-lockfile` | 允许锁文件更新 |
| Design Token 校验 | `pnpm --filter @qingshu/ui lint:tokens` | 门禁 1 |
| 组件三处一致性 | `pnpm run check:sync` | 门禁 2 |
| 类型检查 | `pnpm --filter @qingshu/ui types` | 门禁 3 |

**gh-pages.yml**（`name: github pages`）：

| 步骤 | 命令 | 说明 |
| --- | --- | --- |
| 安装 pnpm | `npm install --global pnpm` | — |
| 安装依赖 | `pnpm install` | 按锁文件 |
| 构建 | `pnpm run build:site` | 聚合构建 |
| 部署 | Deploy | 发布到 GitHub Pages |

注意：取证时 gh-pages 工作流的构建命令写的是 `pnpm run build:site`，与根 `package.json` 中登记的 `build:site` 脚本一致；`build:site` 内部先跑 `check:sync`，故部署前也会过一致性校验。

### 测试覆盖现状

| 类型 | 覆盖 | 位置 |
| --- | --- | --- |
| 组件单元测试 | 取证时未见专门框架/用例 | — |
| MCP 功能测试 | 工具注册与查询 | `packages/ui-mcp-server/test.mjs` |
| 类型检查 | 全量 Vue/TS | `vue-tsc`（types + build） |
| token 合规 | 组件样式 | `check-tokens.cjs` |
| 三处一致性 | 组件/文档/演示 | `check-component-sync.cjs` |

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| CI 工作流目录 | `.github/workflows/` | 两个 yml |
| 门禁节点版本 | Node 20（token 工作流） | gh-pages 未显式固定版本 |
| 包管理器 | pnpm | CI 全局安装 |
| 测试脚本 | `packages/ui-mcp-server/test.mjs` | 随 MCP 包 |
| 构建脚本 | 根 `build:site` | 聚合命令 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| CI token 门禁失败 | 本地 lint:tokens | 修硬编码后再推 |
| CI 一致性失败 | check:sync | 补齐三处 |
| CI 类型失败 | vue-tsc types | 修类型错误 |
| gh-pages 未部署 | 构建步骤是否成功 | 构建失败不部署 |
| MCP 测试失败 | test.mjs 断言 | 查工具注册/查询变更 |

<div class="faq">
  <div class="faq-item">
    <h4>本地没跑 CI 命令会怎样？</h4>
    <p>PR/push 时 CI 会跑同样三道门禁，失败则 PR 不可合并或部署中断。建议提交前本地先跑，省一轮往返。</p>
  </div>
  <div class="faq-item">
    <h4>为什么没有组件单元测试？</h4>
    <p>取证时仓库未见专门的组件测试框架与用例，质量主要靠类型检查 + token 合规 + 三处一致性 + MCP 功能测试保障。若后续引入单测，需同步更新本节与本套文档。</p>
  </div>
  <div class="faq-item">
    <h4>两条工作流的 pnpm install 参数不同，有问题吗？</h4>
    <p>ui-token-check 用 <code>--no-frozen-lockfile</code>（允许锁文件更新），gh-pages 用默认（按锁文件）。差异是现状；发布场景建议保持锁文件稳定，避免构建漂移。</p>
  </div>
</div>

失败处理见[故障排查](/projects/qswui/dev/04-troubleshooting.html)；门禁规则见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

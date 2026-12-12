---
layout: DocLayout
sidebar: false
title: '03 测试与 CI'
tagline: 'MCP test.mjs、两条 GitHub Actions 工作流与本地复现命令'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'GitHub Actions + Node.js test + vue-tsc'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 的验证体系分本地与 CI 两层：本地有 MCP 服务器的功能测试（`test.mjs`）与类型/token/一致性检查；CI 有两条工作流——`ui-token-check.yml`（质量门禁）与 `gh-pages.yml`（构建部署）。本篇汇总测试文件、CI 阶段、门禁项与本地复现命令，让改动在提交前就能按 CI 标准自检。校验脚本原理见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

## 核心特性

- **MCP 功能测试** — `packages/mcp-server/test.mjs` 验证工具注册与查询行为。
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
pnpm --filter @qsw/ui lint:tokens   # 门禁 1：token 合规
pnpm run check:sync                  # 门禁 2：三处一致性
pnpm --filter @qsw/ui types          # 门禁 3：类型检查
```

验证：三项退出码 0。与 CI 用同一套命令，本地过则 CI 基本过。

### MCP 功能测试

```bash
# 仓库根执行
node packages/mcp-server/test.mjs
```

`test.mjs` 随 MCP 包在 0.0.20 版本重构过（CHANGELOG 记「重构测试脚本并完善 README 文档」），验证工具注册与查询。验证：测试脚本退出码 0、无断言失败。

### 类型检查范围

`pnpm --filter @qsw/ui types` 执行 `vue-tsc --noEmit`，覆盖 `packages/ui` 全部 Vue/TS 源码。构建时还有一次 `vue-tsc --emitDeclarationOnly` 产出 `.d.ts`，两者共用类型规则。

### CI 工作流

**ui-token-check.yml**（`name: UI Token Compliance`）：

| 步骤 | 命令 | 说明 |
| --- | --- | --- |
| 环境 | `node-version: 20` | 固定 Node 20 |
| 安装 pnpm | `npm install --global pnpm` | — |
| 安装依赖 | `pnpm install --no-frozen-lockfile` | 允许锁文件更新 |
| Design Token 校验 | `pnpm --filter @qsw/ui lint:tokens` | 门禁 1 |
| 组件三处一致性 | `pnpm run check:sync` | 门禁 2 |
| 类型检查 | `pnpm --filter @qsw/ui types` | 门禁 3 |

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
| MCP 功能测试 | 工具注册与查询 | `packages/mcp-server/test.mjs` |
| 类型检查 | 全量 Vue/TS | `vue-tsc`（types + build） |
| token 合规 | 组件样式 | `check-tokens.cjs` |
| 三处一致性 | 组件/文档/演示 | `check-component-sync.cjs` |

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| CI 工作流目录 | `.github/workflows/` | 两个 yml |
| 门禁节点版本 | Node 20（token 工作流） | gh-pages 未显式固定版本 |
| 包管理器 | pnpm | CI 全局安装 |
| 测试脚本 | `packages/mcp-server/test.mjs` | 随 MCP 包 |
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

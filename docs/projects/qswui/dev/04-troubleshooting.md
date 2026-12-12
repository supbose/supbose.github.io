---
layout: DocLayout
sidebar: false
title: '04 故障排查'
tagline: '构建失败、token 违规、三处不一致、MCP 启动失败与文档站异常的症状处理'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: '全链路'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

本篇按症状给 Qsw UI 工程常见问题的处理顺序：从组件库构建、token/一致性校验、MCP 服务器、H5 预览到文档站与发布。每条遵循「现象 → 先检查 → 怎么处理」，先给可复制命令再解释原因。规则与上限见[限制与错误](/projects/qswui/reference/04-limits-and-errors.html)，校验原理见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

## 核心特性

- **按症状组织** — 不按错误码罗列，而是从用户看到的现象倒推检查路径。
- **命令可复制** — 每个检查点给具体 pnpm 命令与执行目录。
- **覆盖全链路** — 组件库 / 校验 / MCP / H5 / 文档站 / CI 六类问题。
- **与门禁对齐** — 处理步骤与 CI 三道门禁一致，本地修好即可过 CI。

## 使用场景

- 构建或 CI 突然失败，不知从哪查起。
- MCP 接好后 AI 查不到组件。
- 文档站/H5 预览不显示或显示旧内容。
- 升级依赖后行为异常。

## 快速上手

### 组件库构建失败

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| build 第一步就停 | `pnpm --filter @qingshu/ui lint:tokens` 输出 | 按行号改硬编码视觉值为 `var(--qsw-*)` |
| vite build 报错 | 终端错误栈 | 检查 SCSS 语法、组件 import 路径 |
| 没有 .d.ts | vue-tsc 步骤输出 | 修类型错误；确认 clean-dts 未误删 |
| 产物缺失 | `ls packages/ui/dist` | 重跑 `pnpm --filter @qingshu/ui build` |

### token 合规失败

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| hex-color 命中 | 报错行 | 颜色改 token，如 `#0080ff` → `var(--qsw-primary)` |
| length-unit 命中 | 报错行 | 尺寸改 `var(--qsw-space-*)` / `--qsw-radius-*` |
| time-literal / easing 命中 | 报错行 | 改 `var(--qsw-duration-*)` / `--qsw-easing` |
| prop-number 命中 | 报错行 | font-weight/line-height/opacity/z-index 改对应 token；动画端点 0/1 放行 |
| 确需字面量 | 业务约束 | 上一行加 `/* qsw-token-exempt: 原因 */` |

### 三处一致性失败

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| check:sync 退出码 1 | 报错列出的缺失项 | 补 docs-new 组件页 / H5 Demo 文件 / App.vue 路由 key |
| 组件数对不上 | `src/index.ts` 的 components 数组 | 以它为基准增删，不改 readme 的旧数字 |
| 名称匹配不上 | kebab 归一规则 | `QswButton` → `button`，按 kebab 命名文件与 key |

### MCP 服务器问题

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| 客户端无工具图标 | 配置 JSON 是否正确、是否重启 | npx 模式填 `npx -y @qingshu/ui-mcp-server`；开发模式跑 `pnpm --filter @qingshu/ui-mcp-server build` 并核对 dist/index.js 路径 |
| 启动即退出 | stderr 日志 | 初始化失败写 stderr 且退出码 1；开发模式设 `QSW_UI_ROOT` 为含 packages/ui 的仓库根，发布模式确认内嵌 metadata 完整 |
| 查组件返回空 | 组件名写法 | 用 `list_components` 拿准确名 |
| 需要 Tailwind / CSS 形态 | 源码目录 | 快照目录已删除，复制 Vue SFC 模板自行改造 |
| 文档改了没生效 | 运行模式 | 发布模式数据定格于发包时，需新版本；开发模式重启 MCP 即读最新源码 |

### H5 预览问题

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| 文档站预览空白 | `docs-new/public/demo/` 有无产物 | 跑 `pnpm run h5:build` 同步 |
| 预览是旧组件 | `@qingshu/ui/dist` 是否重建 | 先 `pnpm --filter @qingshu/ui build` |
| hash 路由跳不过 | key 是否在白名单 | 按 kebab-case 核对 App.vue readHash |
| h5:build 报不一致 | check:sync | 补演示文件与路由 |

### 文档站与发布问题

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| 新站构建异常 | VitePress alpha 版本 | 查 lock 文件，核验 shiki 双版本，必要时回退 |
| GitHub Pages 未更新 | Actions 构建日志 | 构建失败则不部署，修构建错误 |
| 老站与新站内容不同 | 用的构建命令 | docs:build 老站，docs:new:build 新站 |
| 升级后样式异常 | token 默认值是否变化 | 对照新版本 token 表调整覆盖 |

## 配置

排查时常用的检查命令汇总（仓库根执行）：

| 命令 | 用途 |
| --- | --- |
| `pnpm run check:sync` | 三处一致性 |
| `pnpm --filter @qingshu/ui lint:tokens` | token 合规 |
| `pnpm --filter @qingshu/ui types` | 类型检查 |
| `pnpm --filter @qingshu/ui build` | 组件库完整构建 |
| `pnpm run build:site` | 聚合构建 |
| `node packages/ui-mcp-server/test.mjs` | MCP 功能测试 |
| `pnpm run h5:dev` / `h5:build` | H5 预览 |

## 注意事项

处理问题时遵守两条原则：**先用命令取证再改**（按上表「先检查」列执行），**改完过门禁**（三道检查 + build:site）。不要凭现象猜改源码，也不要跳过校验直接交付。

<div class="faq">
  <div class="faq-item">
    <h4>问题在 CI 才出现，本地怎么复现？</h4>
    <p>按 <code>ui-token-check.yml</code> 的步骤本地依次跑 lint:tokens → check:sync → types，环境一致（Node 20 + pnpm）。三道过了 CI 通常就过。</p>
  </div>
  <div class="faq-item">
    <h4>改完一处，为什么别处又坏了？</h4>
    <p>因为三处一致性与构建链是联动的：改组件可能影响 token 合规、文档、演示与产物。改完统一跑 <code>pnpm run check:sync</code> + <code>build:site</code>，一次看全。</p>
  </div>
  <div class="faq-item">
    <h4>找不到对应症状怎么办？</h4>
    <p>先跑三道门禁与 <code>build:site</code>，让脚本给出具体失败点；再看 stderr/lock 文件。规则背景见[限制与错误](/projects/qswui/reference/04-limits-and-errors.html)。</p>
  </div>
</div>

架构见[架构与数据流](/projects/qswui/dev/01-architecture.html)；校验原理见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

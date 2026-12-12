---
layout: DocLayout
sidebar: false
title: '04 限制与错误'
tagline: 'VitePress alpha 限制、token 合规约束、一致性规则与常见错误退出码'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'VitePress 2 alpha + 校验脚本'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

本篇汇总 Qsw UI 工程里「会拦你、会报错、有上限」的部分：VitePress alpha 版本带来的限制、`check-tokens.cjs` 与 `check-component-sync.cjs` 两条硬约束、组件形态覆盖的现实边界，以及各脚本的失败退出码与对应处理。它与[故障排查](/projects/qswui/dev/04-troubleshooting.md)互补——本篇列规则与上限，排障篇按症状给处理顺序。

这些限制多数由 CI 的 UI Token Compliance 工作流强制执行（token 合规 + 三处一致性 + 类型检查），本地不通过就无法进入发布。

## 核心特性

- **token 合规硬约束** — `check-tokens.cjs` 扫描 `src/components`，禁止硬编码视觉值，编译期加工只能走 `_tokens.scss` mixin。
- **三处一致性硬约束** — `check-component-sync.cjs` 以 `src/index.ts` 的 components 数组为基准，校验 docs-new 组件页、H5 路由与演示文件，缺漏或多出即退出码 1。
- **类型门禁** — `vue-tsc --noEmit` 类型检查失败即中断 CI。
- **形态覆盖不全** — Tailwind 形态约 38 个、CSS 形态约 24 个组件，非全量；Vue SFC 覆盖全部 42 个。
- **VitePress alpha** — 文档站用 `2.0.0-alpha.2`，为预发布版本，API 与传递依赖可能变动。
- **构建门禁前置** — `build:site` 先跑三处一致性校验，失败即不构建。

## 使用场景

- **改组件前**：先了解 token 与一致性两条约束，避免写完被 CI 打回。
- **新增组件时**：同步准备 docs-new 组件页 + H5 演示文件 + 路由 key。
- **接入 MCP 时**：了解形态覆盖边界，避免查询不存在的形态。
- **升级依赖时**：注意 VitePress alpha 与 shiki 双版本冲突风险。

## 快速上手

### 校验脚本退出码

| 脚本 / 命令 | 失败条件 | 退出码 | 处理 |
| --- | --- | --- | --- |
| `pnpm run check:sync` | 组件在三处的清单不一致 | 1 | 补齐缺失的文档页 / 演示文件 / 路由 |
| `pnpm --filter @qingshu/ui lint:tokens` | 组件含硬编码视觉值 | 非 0 | 改用 `var(--qsw-*)` 或 mixin |
| `pnpm --filter @qingshu/ui types` | TypeScript 类型错误 | 非 0 | 修正类型 |
| `pnpm --filter @qingshu/ui build` | token 校验 / 构建 / 类型产出任一失败 | 非 0 | 按错误信息定位（脚本串了 check-tokens → vite build → vue-tsc → clean-dts） |
| `pnpm run build:site` | 三处一致性校验失败 | 1 | 先 `check:sync` 定位 |

### token 合规的具体边界

| 规则 | 允许 | 禁止 |
| --- | --- | --- |
| 颜色值 | `var(--qsw-primary)` | `#0080ff`、`rgb(...)` 字面量 |
| 尺寸/圆角 | `var(--qsw-radius)` | `6px` 硬编码 |
| 编译期加工 | `_tokens.scss` 的 mixin | 在组件里手写 `color-mix` 表达式（应封装成 mixin） |
| 扫描范围 | `src/components` 下的样式 | mixin 定义文件（`src/styles/_*.scss`）不在扫描范围 |

### 三处一致性的基准

| 位置 | 角色 | 不一致判定 |
| --- | --- | --- |
| `packages/ui/src/index.ts` components 数组 | 唯一基准 | — |
| `docs-new/components/*.md` | 文档页 | 缺组件页或多出页面 |
| `packages/demo-h5/src/App.vue` 路由 + `readHash` 白名单 | H5 路由 | 缺 key 或白名单不含 |
| `packages/demo-h5/src/demos/*Demo.vue` | 演示文件 | 缺文件或多出 |

名称归一规则：PascalCase / kebab 统一转小写 kebab（`QswButton` → `button`、`DatePickerDemo` → `date-picker`）。

### 已知上限

| 项 | 上限 / 现状 | 说明 |
| --- | --- | --- |
| 组件数 | 42（取证时） | 以 components 数组为准，随迭代变化 |
| Tailwind 形态覆盖 | 约 38 / 42 | 非全量，缺失时 MCP 返回 null |
| CSS 形态覆盖 | 约 24 / 42 | 非全量 |
| token 数 | 74（取证时） | 产物 `:root` 定义数 |
| `--qsw-border-width`（演示面板） | ≥ 1px | 演示层下限，公开 token 不受限 |
| `--qsw-border-opacity`（演示面板） | ≥ 10% | 同上 |
| Node.js | ≥ 18 | MCP 服务器前置要求 |
| Vue peer | ^3.3.0 | 低于 3.3 有 peer 警告 |

## 配置

约束相关项集中在构建脚本与 CI，无运行时配置文件。

| 项 | 值 | 说明 |
| --- | --- | --- |
| 一致性脚本 | `scripts/check-component-sync.cjs` | 根脚本 `check:sync` 调用 |
| token 脚本 | `packages/ui/scripts/check-tokens.cjs` | `@qingshu/ui` 的 `lint:tokens` 与 build 调用 |
| CI 工作流 | `.github/workflows/ui-token-check.yml` | push/PR 触发三项门禁 |
| 发布工作流 | `.github/workflows/gh-pages.yml` | `build:site` + 部署 |
| VitePress 版本 | `2.0.0-alpha.2` | 预发布，注意变动 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 构建被 check:sync 拦住 | 新增组件是否漏文档/演示/路由 | 三处缺一不可，按错误提示补齐 |
| token lint 失败 | 是否有硬编码色值/尺寸 | 全部改 `var(--qsw-*)` |
| MCP 形态返回 null | 组件是否维护该形态 | 非全量覆盖，改用 vue 形态 |
| VitePress 构建异常 | alpha 版本与传递依赖 | 锁文件是唯一复现依据，升级需连带核验 shiki 双版本 |
| 演示面板边框拖到 0 | 面板下限 | 被夹到 ≥1px/≥10%，属预期行为 |

<div class="faq">
  <div class="faq-item">
    <h4>这些「上限」是硬编码的吗？</h4>
    <p>不是。组件数、token 数、形态覆盖都是取证时快照，会随迭代变化。真正的硬约束是「三处一致」与「token 合规」两条规则本身，而非具体数字。</p>
  </div>
  <div class="faq-item">
    <h4>为什么用 alpha 版 VitePress？</h4>
    <p>取证时文档站依赖 <code>2.0.0-alpha.2</code>。alpha 意味着 API 与传递依赖（Algolia 搜索客户端、shiki 等）可能变动，因此 <code>pnpm-lock.yaml</code> 是唯一可复现依据，升级需谨慎。</p>
  </div>
  <div class="faq-item">
    <h4>本地怎么提前发现这些问题？</h4>
    <p>提交前依次跑 <code>pnpm run check:sync</code>、<code>pnpm --filter @qingshu/ui lint:tokens</code>、<code>pnpm --filter @qingshu/ui types</code>，与 CI 的三道门禁一致。详见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)。</p>
  </div>
</div>

处理顺序见[故障排查](/projects/qswui/dev/04-troubleshooting.html)；规则原理见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

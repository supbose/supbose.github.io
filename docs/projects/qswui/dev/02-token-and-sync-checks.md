---
layout: DocLayout
sidebar: false
title: '02 Token 合规与三处一致性校验'
tagline: 'check-tokens 与 check-component-sync 的基准、扫描范围、失败条件与修复'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Node.js 脚本 + pnpm scripts'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 用两条自研脚本守住「换肤能力」与「源码/文档/演示不漂移」两条底线：`check-tokens.cjs`（token 合规）与 `check-component-sync.cjs`（三处一致性）。二者在组件库 build 与 CI 工作流中强制运行，任一失败即以退出码 1 中断。本篇讲清两条脚本的权威基准、扫描范围、命中规则、豁免方式与修复路径；架构位置见[架构与数据流](/projects/qswui/dev/01-architecture.html)。

- 脚本位置：`packages/ui/scripts/check-tokens.cjs`、根 `scripts/check-component-sync.cjs`。
- 触发方式：`pnpm --filter @qingshu/ui lint:tokens`（token）、`pnpm run check:sync`（一致性）；`@qingshu/ui` 的 `build` 脚本串了 `check-tokens`，`build:site` 第一步是 `check:sync`。

## 核心特性

- **token 全量扫描** — 递归扫描 `src/components` 下所有 `.scss` / `.vue`，命中硬编码视觉值即失败并打印文件行号。
- **样式块隔离** — 对 `.vue` 只检测 `<style>` 块，非样式区置空但保留行号，避免误报脚本逻辑里的数字。
- **注释剥离** — 先去块/行注释再检测，保留行数以保证报告行号准确。
- **token 引用扣除** — 每行先去掉 `var(--qsw-*)` 再检测裸值，故正确 token 化的值不误报。
- **结构化归一例外** — `scale(1)`、`opacity:0/1`（动画端点）、空 font-family 放行。
- **豁免注释** — 命中行上一行加 `/* qsw-token-exempt: 原因 */`（原因必填）可豁免一行。
- **三处一致性基准** — 以 `src/index.ts` 的 components 数组为唯一基准，校验 docs-new 组件页、H5 路由与演示文件。

## 使用场景

- **改组件样式后**：跑 `lint:tokens` 确认无硬编码。
- **新增组件后**：跑 `check:sync` 确认三处齐全。
- **CI 失败时**：按脚本报错的文件与行号定位。
- **确需字面量时**：用豁免注释并写明原因。

## 快速上手

### 运行校验

```bash
# 仓库根执行
pnpm run check:sync                       # 三处一致性
pnpm --filter @qingshu/ui lint:tokens         # token 合规
pnpm --filter @qingshu/ui types               # 类型检查（CI 第三道门禁）
```

验证：三项均退出码 0；token 脚本成功时输出「通过：扫描 N 个组件文件」。

### token 合规命中规则

`check-tokens.cjs` 的检测分两类，先剥离注释与（.vue 的）非样式区，再去掉 `var(--qsw-*)`，对剩余文本匹配：

| 规则类 | 命中 | 提示 |
| --- | --- | --- |
| 全局 hex 颜色 | `#rgb` / `#rrggbb` 等 | 颜色请用 var(--qsw-*) token |
| 全局函数颜色 | `rgb()` / `rgba()` / `hsl()` / `hsla()` | 同上 |
| 命名颜色 | `white/black/red/.../transparent` | 透明用 --qsw-bg-transparent / --qsw-border-color-transparent |
| 长度单位 | `12px` / `1rem` / `2em` | 尺寸用 --qsw-space-* / --qsw-radius-* |
| 时间字面量 | `300ms` / `0.3s` | 动效时长用 --qsw-duration-* |
| 缓动字面量 | `ease` / `linear` / `cubic-bezier(...)` | 用 --qsw-easing |
| font-family | `font-family: ...` 非空值 | 用 --qsw-font-family |
| scale | `scale(x)`（x≠1） | 用 --qsw-scale-*；scale(1) 放行 |
| 属性+数字 | `font-weight/line-height/z-index` 纯数字 | 用对应 token |
| opacity | `opacity: n`（n≠0/1） | 用 --qsw-opacity-*；0/1 放行 |

### 豁免写法

确需字面量时在命中行上一行加豁免注释（原因必填，正则 `qsw-token-exempt\s*:\s*\S`）：

```scss
/* qsw-token-exempt: 兼容第三方组件固定 1px 边框 */
border-width: 1px;
```

验证：该行被跳过，不算违规。滥用豁免会让换肤能力退化，评审时应说明原因。

### 三处一致性基准

`check:sync` 以 `src/index.ts` 的 components 数组为基准，逐一比对：

| 校验对象 | 路径 | 判定 |
| --- | --- | --- |
| 文档组件页 | `docs-new/components/*.md` | 缺组件页或多出页面 |
| H5 路由 | `packages/demo-h5/src/App.vue` 的路由 key + `readHash` 白名单 | 缺 key 或白名单不含 |
| H5 演示文件 | `packages/demo-h5/src/demos/*Demo.vue` | 缺文件或多出 |

名称归一把 PascalCase / kebab 转小写 kebab（`QswButton` → `button`、`DatePickerDemo` → `date-picker`）。任一处缺漏或多出，脚本以退出码 1 失败并打印具体缺项。

### 常见修复

| 失败提示 | 修复 |
| --- | --- |
| `[qsw-token-lint] 发现 N 处硬编码视觉值` | 按文件:行号把字面量改为 `var(--qsw-*)`，或加豁免注释 |
| `[qsw-sync] 缺少文件：<path>` | 补齐对应文档页 / Demo 文件 |
| 组件数组与文档/H5 数量不符 | 在缺的一侧补组件，或从基准移除（若组件下架） |

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| token 扫描目录 | `packages/ui/src/components` | 递归，含 .scss / .vue |
| 注释剥离 | 块注释 + 行注释 | 保留行数以准确定位 |
| .vue 检测范围 | 仅 `<style>` 块 | 其他区置空 |
| 豁免正则 | `qsw-token-exempt\s*:\s*\S` | 原因必填 |
| 一致性基准 | `src/index.ts` components 数组 | 42 个（取证时） |
| 失败退出码 | 1 | 两脚本一致 |
| CI 工作流 | `ui-token-check.yml` | 三项门禁 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 组件脚本里的数字被误判 | 是否写在 `<style>` 外 | .vue 只检测 style 块，脚本区不检测 |
| token 值仍被报 | 是否 `var(--qsw-...)` 拼写正确 | 正则要求 `--qsw-` 前缀 + 小写字母数字连字符 |
| 想保留字面量 | 豁免注释是否合规 | 上一行加 `qsw-token-exempt: 原因`，原因必填 |
| check:sync 报缺项 | 三处是否同步 | 新增组件必须同时补文档页 + H5 演示 + 路由 |
| CI 通过但本地没跑 | — | CI 门禁与本地命令一致，提交前应本地先跑 |

::: warning token 脚本的一处源码瑕疵
取证时 `check-tokens.cjs` 第 157 行在构造 issues 时使用 `original[idx]?.trim() ?? rawLine.trim()`，其中 `rawLine` 未定义。正常路径 `original[idx]` 存在不会触发；仅当命中行号越界（如文件行数与分割结果不一致）才会落到 `rawLine` 而抛错。这是源码现状，遇到该异常需回看实际命中文件，通常修掉硬编码后即不再触发。
:::

<div class="faq">
  <div class="faq-item">
    <h4>为什么组件样式禁止硬编码，连 1px 都不行？</h4>
    <p>因为换肤承诺「覆盖 token 即可」，任何硬编码值都会在某些主题下破坏一致性（例如暗色下白边刺眼）。确需固定值可用专属 token 或豁免注释并写明原因。</p>
  </div>
  <div class="faq-item">
    <h4>豁免注释会掩盖问题吗？</h4>
    <p>会，所以它要求「原因必填」并在 CI 输出里仍会记录命中行。建议只在编译期常量或动画端点等确实无法 token 化的场景使用，并在 code review 时核对原因。</p>
  </div>
  <div class="faq-item">
    <h4>新增组件最少要改几处才能过 check:sync？</h4>
    <p>四处：组件源码与 <code>src/index.ts</code> 注册（基准）、docs-new 组件页、H5 演示文件、App.vue 路由 key 与白名单。形态快照（tailwind/css）可后补，不影响 check:sync。</p>
  </div>
</div>

CI 门禁见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)；token 清单见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。

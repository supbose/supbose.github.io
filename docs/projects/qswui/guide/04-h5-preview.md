---
layout: DocLayout
sidebar: false
title: '04 H5 预览应用'
tagline: '@qingshu/demo-h5 的启动、构建、演示约定与真机扫码预览链路'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vue 3 + Vite + pnpm workspace'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

`@qingshu/demo-h5`（`packages/demo-h5`）是 Qsw UI 的移动端预览应用：一个独立的 Vue 3 + Vite 应用，把 42 个组件的演示页聚合到一个可交互的 H5 页面，构建后可部署供真机扫码预览。它以 `workspace:*` 依赖本地 `@qingshu/ui`，因此组件库改了什么，预览应用直接消费最新源码产物。

预览应用是「三处一致性」校验的一环：根脚本 `check-component-sync.cjs` 以 `src/index.ts` 的 components 数组为基准，校验 H5 的 `App.vue` 路由 key、`readHash` 白名单与 `demos/*Demo.vue` 演示文件是否齐全，任一处缺漏或多出都以退出码 1 失败。构建时 `sync-to-docs.cjs` 把 dist 产物同步到 `docs-new/public/demo/`，使文档站能内嵌预览。

## 核心特性

- **独立可构建** — `pnpm run h5:build` 单独产出 `dist-h5/`，可独立部署。
- **本地组件库直连** — 依赖 `workspace:*` 指向 `@qingshu/ui`，预览始终跟源码同步。
- **42 个演示文件** — `src/demos/<组件>Demo.vue` 与组件一一对应，由一致性脚本校验。
- **hash 路由** — `App.vue` 用 hash 路由切换演示，`readHash` 白名单防止非法 key。
- **随文档站部署** — 构建后同步到 `docs-new/public/demo/`，文档站提供「在文档中预览」入口。
- **一致性强制** — 新增组件若缺演示文件或路由，CI 直接失败。

## 使用场景

- **本地开发组件**：`pnpm run h5:dev` 启动开发服务器，边改组件边在移动端视图看效果。
- **真机验证**：`pnpm run h5:build` + `pnpm run h5:preview`，手机扫码/访问局域网地址验证响应式与触摸交互。
- **整站构建**：`pnpm run build:site` 把 H5 作为其中一环，产出可部署的文档站 + 演示资源。
- **文档内嵌演示**：docs-new 的 MobilePreview 组件加载 `/demo/` 下的 H5 产物，在桌面文档页展示手机预览。

## 快速上手

### 前置条件

- 在仓库根 `qsw/ui` 执行，`pnpm install` 已完成。
- `@qingshu/ui` 已可构建（`packages/ui/dist/` 存在或先跑 `pnpm --filter @qingshu/ui build`）。

### 本地启动

```bash
# 仓库根执行
pnpm run h5:dev
```

验证：Vite 输出本地地址（默认 `http://localhost:5173` 附近），浏览器打开可见组件演示列表，切换无 404。

### 构建预览应用

```bash
# 仓库根执行
pnpm run h5:build
# 等价于：pnpm --filter @qingshu/demo-h5 build
# 内部：vite build && node scripts/sync-to-docs.cjs
```

验证：`dist-h5/` 下有 `index.html` 与 `assets/`；`docs-new/public/demo/` 出现同步产物（index.html 与 assets）。

### 整站构建

```bash
# 仓库根执行：组件库 → H5 → 文档站
pnpm run build:site
```

验证：`dist-docs-new/`、`dist-h5/`、`dist-packages/` 三个目录均生成，且 `dist-docs-new/demo/` 内嵌预览资源。该命令先跑 `check-component-sync.cjs`，任一处不一致会中断。

### 真机预览

```bash
pnpm run h5:preview
```

用手机访问终端输出的 Network 地址（需与电脑同网）；或在文档站 `/demo/` 路径打开，验证移动端布局与组件触摸交互。二维码由根依赖 `qrcode` 生成（根脚本 `site:preview` → `scripts/build_preview.py`）。

## 配置

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 包名 / 版本 | `@qingshu/demo-h5` / `0.1.0` | `private: true`，不发布到 npm |
| 构建输出 | `dist-h5/` | Vite 产物，随文档站部署 |
| 同步目标 | `docs-new/public/demo/` | 由 `scripts/sync-to-docs.cjs` 复制 |
| 组件库依赖 | `@qingshu/ui: workspace:*` | 指向本地包，非 registry 版本 |
| Vue 版本 | `^3.5.13` | 应用自身依赖 |
| 路由方式 | hash 路由 | `App.vue` 的 `readHash` 白名单校验 key |

演示文件约定：

| 约定 | 规则 | 校验方 |
| --- | --- | --- |
| 文件命名 | `src/demos/<PascalCase组件名>Demo.vue` | `check-component-sync.cjs` |
| 路由 key | kebab-case（如 `chat-bubble`） | `App.vue` 路由 + 白名单 |
| 缺失/多余 | 与组件数组逐一比对 | 退出码 1 失败 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| `h5:build` 报三处不一致 | 新增组件是否缺 Demo 文件或路由 | 跑 `pnpm run check:sync` 看具体缺哪个，补齐后重试 |
| 文档站预览空白 | `docs-new/public/demo/` 是否有产物 | 需先 `h5:build` 执行同步，或跑整站 `build:site` |
| 预览组件是旧版 | `@qingshu/ui/dist` 是否重新构建 | H5 依赖 workspace 产物，改组件后先 `pnpm --filter @qingshu/ui build` |
| hash 路由跳不过去 | key 是否在 `readHash` 白名单 | 非法 key 被拦截，按 kebab-case 规则核对 |

<div class="faq">
  <div class="faq-item">
    <h4>预览应用为什么不发布到 npm？</h4>
    <p>它是内部验证工具（<code>private: true</code>），随文档站部署即可，没有作为库被消费的价值。真正发布的是 <code>@qingshu/ui</code> 与 <code>@qingshu/ui-mcp-server</code>。</p>
  </div>
  <div class="faq-item">
    <h4>h5:build 与 build:site 里都构建 H5，会重复吗？</h4>
    <p><code>build:site</code> 串起「组件库 → H5 → docs-new」三步，其中调用的正是 <code>h5:build</code>。单独想验证 H5 用前者，要出完整可部署站点用后者。</p>
  </div>
  <div class="faq-item">
    <h4>演示文件写错了会影响组件库构建吗？</h4>
    <p>不会直接影响 <code>@qingshu/ui</code> 的 library 构建，但会让 <code>check:sync</code> 与 CI 的 UI Token Compliance 工作流失败，进而卡住发版门禁。详见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)。</p>
  </div>
</div>

更多见[文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html)与[一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。

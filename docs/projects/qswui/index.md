---
layout: DocLayout
sidebar: false
title: 'Qsw UI (qswui)'
tagline: 'Vue 3 轻量组件库，42 组件、Vue SFC 源码、74 个 Design Token，配套 MCP 服务器让 AI 直接查组件'
tags: [组件库, Vue 3, TypeScript]
icon: /icons/qswui.svg
headerIcon: /icons/qswui-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/qsw/ui
download: ''
website: https://ui.qsw.us.ci/
version: v0.0.24-beta.1
platform: '跨平台（Vue 3 / Node.js 18+）'
type: Web 应用
stack: 'Vue 3 + TypeScript + Vite 6 + Sass + Design Token'
---

## 快速入口

<div class="info-grid">
  <div class="info-item">
    <div class="label">① 权威文档与在线预览</div>
    <div class="value">完整组件文档、可交互示例、真机扫码与 H5 演示在 qsw/ui 文档站：<a href="https://ui.qsw.us.ci/" target="_blank" rel="noopener">打开在线文档</a> · <a href="/projects/qswui/guide/05-online-preview.html">跳转与真机查看说明</a></div>
  </div>
  <div class="info-item">
    <div class="label">② 组件目录（42 篇静态参考）</div>
    <div class="value">每个组件一篇，含 Props / Events / Slots、类型定义与示例，顶部标注权威源：<a href="/projects/qswui/components/01-alert.html">从 Alert 开始</a> · <a href="/projects/qswui/README.html#组件">完整清单</a></div>
  </div>
</div>

本站是 qswui 的**静态参考补充**：组件页可离线速查，但可交互示例与真机效果以 qsw/ui 文档站为准，遇到差异请信赖上游。左侧文档树分组**默认折叠**，点分组标题即可展开：使用指南 `05` 说明如何跳转与真机查看，42 个组件独立成「组件」分组（`01`–`42`）。

## 项目定位

Qsw UI（仓库 `supbose/qsw/ui`，包名前缀 `@qsw`，早期品牌 TailUno Component）是一套 **Vue 3 轻量组件库**：以 Design Token 驱动主题、以「纯 DOM + 原子 CSS」为设计取向，提供 42 个常用组件，并把每个组件同时维护成 **Vue SFC / Tailwind 行内类 / CSS 类** 三种形态源码，供使用者按项目技术栈任选。

它解决的问题是「组件库既要开箱即用、又要能零成本换肤」：组件样式全部引用 `--qsw-*` CSS 变量（当前 74 个 token），不出现硬编码色值或尺寸，覆盖变量即可换肤；视觉层不依赖 JS（95% 以上组件为纯 DOM + CSS），build 产物是一份 `style.css` 加 ESM/CJS 双格式 JS。项目同时提供一个 **MCP 服务器**（`@qingshu/ui-mcp-server`），让 AI 助手通过 stdio 协议直接查询组件 API、文档、示例与 Vue SFC 源码，发布模式无需索引库、开发模式读源码。

整套工程是 pnpm workspace 单仓多包，从源码到可发布包、组件文档站、H5 预览应用、MCP 服务器在同一仓库内构建与校验。主要面向三类人：**业务开发者**（引入组件库、按需换肤）、**组件库二次开发者**（新增/改造组件、维护 token）、**AI 工具集成者**（接入 MCP 服务器让助手理解这套组件）。

### 构建单元

| 构建单元 | 包名 / 目录 | 职责 | 独立产物 | 数据落点 |
| --- | --- | --- | --- | --- |
| 根工程 | `tailuno-components`（仓库根 `package.json`） | workspace 编排、文档站与预览站构建脚本、组件三处一致性校验 | 无独立 npm 产物（脚本聚合） | `dist-docs-new/`、`dist-h5/`、`dist-packages/` |
| UI 组件库 | `@qingshu/ui` · `packages/ui` | 42 个 Vue 3 + TS 组件的权威实现、Design Token 定义、暗色 composable | `packages/ui/dist`（ESM/CJS + `style.css` + `.d.ts`） | 构件产物落 `dist/` |
| Tailwind 形态包 | `@tailuno/ui-components` · `packages/ui-components` | 组件的 Tailwind 行内类形态（38 个目录的 `Inline.vue`） | 演示/源码快照，非发布主产物 | 源码目录 |
| CSS 形态包 | `@tailuno/ui-components-css` · `packages/ui-components-css` | 组件的 CSS 类形态（24 个目录的 `CssClass.vue` + `index.css`） | 源码快照 | 源码目录 |
| H5 预览应用 | `@qingshu/demo-h5` · `packages/demo-h5` | 移动端组件预览应用，构建后随文档站部署供真机扫码 | `dist-h5/` + 同步到 `docs-new/public/demo/` | 静态文件 |
| MCP 服务器 | `@qingshu/ui-mcp-server` · `packages/ui-mcp-server` | 7 个 MCP 工具，动态读源码回答组件查询 | `packages/ui-mcp-server/dist`（`qsw-ui-mcp` 可执行） | stdio 通信，无持久化 |
| 辅助插件/脚本 | `@tailuno/markdown-it-demo-plugin`、`@tailuno/scripts` | 文档站演示块渲染插件、构建辅助脚本 | 内部包 | 源码目录 |

各单元通过 pnpm workspace 协作：`@qingshu/demo-h5` 以 `workspace:*` 依赖 `@qingshu/ui`，`@qingshu/ui-mcp-server` 在运行时直接读取仓库源码文件；根脚本 `build:site` 串起组件库构建 → H5 构建 → 新文档站构建。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [Qsw UI 文档中心](/projects/qswui/README.html) |
| 使用指南 | 安装引入、组件使用、主题换肤、暗色与季节色板、H5 预览、在线预览与真机查看 | [01 安装与引入](/projects/qswui/guide/01-getting-started.html) |
| 参考手册 | 组件 API、Design Token、MCP 工具、脚本命令、限制与错误 | [01 组件 API 参考](/projects/qswui/reference/01-component-api.html) |
| 组件 | 42 个组件逐篇 API 与示例（静态参考，标注权威源外链） | [01 Alert 提示](/projects/qswui/components/01-alert.html) |
| 部署运维 | 组件包发布、文档站与预览站构建部署、CI、升级回滚 | [01 构建与发布](/projects/qswui/deploy/01-build-and-publish.html) |
| 开发维护 | 架构与数据流、token 合规与一致性校验、测试 CI、故障排查 | [01 架构与数据流](/projects/qswui/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/qswui/license/PROJECT_NOTICE.html) |

## 整体架构

```text
开发者 / AI 客户端
  ├─ npm 安装 @qingshu/ui ──────▶ 业务项目（import 组件 + style.css；覆盖 --qsw-* token 换肤）
  ├─ 浏览器访问 ────────────▶ 组件文档站 docs-new（VitePress，含 H5 预览 / Token 设置面板）
  ├─ 真机扫码 ──────────────▶ H5 预览应用 dist-h5（随文档站部署于 /demo/）
  └─ MCP stdio ─────────────▶ qsw-ui-mcp ──发布读内嵌 metadata / 开发读源码──▶ packages/ui + docs-new

构建期（pnpm workspace）
  src/index.ts ──vite lib build──▶ dist/{index.js,index.cjs,style.css}
  src/**/*.vue ──vue-tsc────────▶ dist/*.d.ts
  check-tokens.cjs ──校验────────▶ 组件样式必须只消费 var(--qsw-*)
  check-component-sync.cjs ─────▶ UI 库 / docs-new / H5 demo 三处组件清单一致
```

关键点：**`@qingshu/ui` 是组件的唯一权威实现**，Tailwind 与 CSS 形态目录是同源的不同写法快照；文档站、H5 演示、MCP 查询都从这套源码派生。`check-component-sync.cjs` 以 `src/index.ts` 的 `components` 数组为唯一基准，校验文档站组件页、H5 路由 key 与演示文件是否齐全，任一处缺漏即退出码 1。`check-tokens.cjs` 在构建与 CI 中强制组件样式不得出现硬编码视觉值。默认零运行时服务——所有产物都是静态文件，MCP 服务器是按需启动的本地进程。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 安装组件库（ npm ）</div>
    <div class="value"><code>pnpm add @qingshu/ui</code>（或 npm/yarn），在入口 <code>import '@qingshu/ui/style.css'</code> 后按需 <code>import { QswButton } from '@qingshu/ui'</code>；peer 依赖 Vue ^3.3</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 免安装复制源码</div>
    <div class="value">组件提供 vue / tailwind / css 三种形态源码，复制组件代码到业务项目即可；tailwind 形态需项目已配置 Tailwind/UnoCSS 与 primary 色</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 自建文档站 / 预览</div>
    <div class="value">根目录 <code>pnpm run docs:new:dev</code>（文档站）、<code>pnpm run h5:dev</code>（H5 预览）；整站构建 <code>pnpm run build:site</code> 产出 dist-docs-new / dist-h5</div>
  </div>
  <div class="info-item">
    <div class="label">AI 集成（ MCP ）</div>
    <div class="value"><code>pnpm --filter @qingshu/ui-mcp-server build</code> 后配置客户端指向 <code>packages/ui-mcp-server/dist/index.js</code>，设 <code>QSW_UI_ROOT</code> 为仓库根路径</div>
  </div>
</div>

### 首次使用

1. 在业务项目安装组件库：`pnpm add @qingshu/ui`，Vue 版本需 ≥ 3.3；验证：`node_modules/@qingshu/ui/dist/` 下有 `index.js` / `index.cjs` / `style.css` / `index.d.ts`
2. 应用入口引入一次全局样式 `import '@qingshu/ui/style.css'`；验证：页面出现默认主题（`--qsw-primary` 默认 `#0080ff`）
3. 按需引入组件 `<script setup>import { QswButton } from '@qingshu/ui'</script>`，模板用 `<qsw-button>`；验证：按钮渲染且带 `qsw-` 前缀类名
4. 需要换肤时在全局 CSS 覆盖 `--qsw-*` 变量（如 `--qsw-primary`）；暗色模式配合 `useDark()` composable；验证见[换肤与暗色](/projects/qswui/guide/03-theming-and-dark-mode.html)
5. 想让 AI 助手查询组件，构建并接入 MCP 服务器；验证：客户端出现 `qsw-ui` 工具图标，调用 `list_components` 返回 42 个组件；详见[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)
6. 组件源码贡献者改组件后，务必跑 `pnpm run check:sync` 与 `pnpm --filter @qingshu/ui lint:tokens`；验证：两项均退出码 0，否则 CI 会拦截；详见[一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)

::: tip 三条路线怎么选
只想用组件：读[安装与引入](/projects/qswui/guide/01-getting-started.html)与[组件使用](/projects/qswui/guide/02-using-components.html)；要换肤：读[换肤与暗色](/projects/qswui/guide/03-theming-and-dark-mode.html)；要贡献或接入 AI：读[开发维护](/projects/qswui/dev/01-architecture.html)与[MCP 参考](/projects/qswui/reference/03-mcp-server.html)。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>根 package.json 的 0.0.24-beta.1 与 @qingshu/ui 的 0.1.0 是哪个版本？</h4>
    <p>两者含义不同：根 <code>package.json</code> 的 <code>version: 0.0.24-beta.1</code> 是仓库/文档站的整体版本（CHANGELOG 记到此版本），也是本站在 <code>projects.js</code> 登记的版本；<code>packages/ui/package.json</code> 的 <code>0.1.0</code> 是可 npm 发布组件库 <code>@qingshu/ui</code> 的独立版本。写文档按各自构建单元分别写，不互相覆盖。</p>
  </div>
  <div class="faq-item">
    <h4>42 个组件与 readme 里「30+」不一致，以哪个为准？</h4>
    <p>以 <code>packages/ui/src/index.ts</code> 的 <code>components</code> 数组为准——当前注册 42 个组件，<code>docs-new/components/index.md</code> 也写 42。根 <code>readme.md</code> 的「30+」是早期 TailUno 演示阶段的旧描述，未随迁移更新。权威计数由 <code>check-component-sync.cjs</code> 在 CI 中强制。</p>
  </div>
  <div class="faq-item">
    <h4>改了组件，为什么文档站和 H5 预览也要同步改？</h4>
    <p>三处（UI 库组件注册、docs-new 组件页、H5 demo 文件与路由）由 <code>check-component-sync.cjs</code> 强制一致：新增组件若缺文档页或缺演示文件，校验以退出码 1 失败，CI 的 UI Token Compliance 工作流会拦截。改动后本地先跑 <code>pnpm run check:sync</code>。</p>
  </div>
  <div class="faq-item">
    <h4>组件样式能直接写死颜色吗？</h4>
    <p>不能。<code>check-tokens.cjs</code> 扫描 <code>src/components</code>，禁止硬编码视觉值，所有颜色/尺寸/圆角必须走 <code>var(--qsw-*)</code>；编译期加工只能用 <code>_tokens.scss</code> 的 mixin。这样才能保证覆盖 token 即可换肤。mixin 定义文件本身不在扫描范围内。</p>
  </div>
</div>
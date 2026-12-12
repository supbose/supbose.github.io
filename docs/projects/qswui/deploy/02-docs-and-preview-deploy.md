---
layout: DocLayout
sidebar: false
title: '02 文档站与预览站部署'
tagline: 'docs 老站与 docs-new 新站构建、build:site 聚合与 GitHub Pages'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'VitePress 2 alpha + GitHub Actions'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

仓库里有两套 VitePress 文档站：`docs/`（老站，标题 TailUno Component）与 `docs-new/`（新站，标题 `@qingshu/ui`，42 组件 + Token 设置面板 + H5 内嵌预览）。当前主推 docs-new，`build:site` 聚合命令构建的是新站。本篇讲清两套站的构建命令、产物落点、H5 预览如何随站部署，以及 GitHub Pages 自动发布工作流。组件库产物发布另见[构建与发布](/projects/qswui/deploy/01-build-and-publish.html)。

所有命令在仓库根 `qsw/ui` 执行。文档站用 `vitepress 2.0.0-alpha.2`（预发布版本）。

## 核心特性

- **两套站并存** — docs 老站供历史对照（`docs:build`），docs-new 新站是当前主站（`docs:new:build`）。
- **聚合构建** — `build:site` 串起三处一致性校验 → 组件库构建 → H5 构建 → 新文档站构建。
- **H5 内嵌** — H5 构建后由 `sync-to-docs.cjs` 复制到 `docs-new/public/demo/`，文档站可展示手机预览。
- **Token 设置面板** — docs-new 有 TokenSettings / AppearanceCycleButton 等自定义组件，支持实时调 token 与亮/暗/护眼切换。
- **GitHub Pages 自动发布** — `gh-pages.yml` 工作流在 push 时跑 `build:site` 并部署。
- **二维码预览** — 根脚本 `site:preview`（`build_preview.py`）配合 `qrcode` 生成真机扫码链接。

## 使用场景

- **本地写文档**：`pnpm run docs:new:dev` 启动新站开发服务器，热更新。
- **本地验证整站**：`pnpm run build:site` 产出完整可部署内容。
- **自动发布**：push 到触发分支，GitHub Pages 工作流自动构建部署。
- **真机预览**：`pnpm run site:preview` 生成含二维码的预览。

## 快速上手

### 前置条件

- Node.js ≥ 18、pnpm、`pnpm install` 完成。
- 新站依赖 `@qingshu/ui` 已构建（`build:site` 会自动先构建，单独 `docs:new:build` 需提前准备）。

### 本地开发

```bash
# 仓库根执行
pnpm run docs:new:dev     # 新站开发服务器（docs-new）
pnpm run docs:dev         # 老站开发服务器（docs）
pnpm run docs:new:preview # 预览新站构建产物
```

验证：浏览器打开终端输出地址，新站能看到 42 组件文档、Token 设置按钮与 H5 预览入口。

### 构建命令对照

| 命令 | 作用 | 产物 |
| --- | --- | --- |
| `pnpm run docs:build` | 构建老站 docs | VitePress 默认输出（docs/.vitepress/dist） |
| `pnpm run docs:new:build` | 构建新站 docs-new | `dist-docs-new/` |
| `pnpm run h5:build` | 构建 H5 预览并同步 | `dist-h5/` + `docs-new/public/demo/` |
| `pnpm run build:site` | 聚合：校验 + 组件库 + H5 + 新站 | `dist-docs-new/`、`dist-h5/`、`dist-packages/` |

`build:site` 的实际链：

```bash
node scripts/check-component-sync.cjs \
  && pnpm --filter @qingshu/ui build \
  && pnpm run h5:build \
  && pnpm run docs:new:build
```

验证：三目录均生成；`dist-docs-new/demo/` 内有 H5 产物；三处一致性校验通过（否则第一步即退出码 1）。

### 配置要点

新站 `docs-new/.vitepress/config.mts`：

| 项 | 值 / 说明 |
| --- | --- |
| title | `@qingshu/ui` |
| 组件文档 | `docs-new/components/*.md`，侧边栏逐组件列出 |
| 演示插件 | `vitepress-demo-plugin` + markdown-it-container 渲染示例 |
| 自定义组件 | AppearanceCycleButton / TokenSettings / MobilePreview / H5ThemeBridge |
| H5 资源 | 从 `/demo/` 加载（由 sync-to-docs.cjs 同步） |

老站 `docs/.vitepress/config.*`：标题 `TailUno Component`，描述 `custom components`，保留供历史对照。

### GitHub Pages 工作流

`.github/workflows/gh-pages.yml`：

| 步骤 | 命令 | 说明 |
| --- | --- | --- |
| 安装 pnpm | `npm install --global pnpm` | 环境准备 |
| 安装依赖 | `pnpm install` | — |
| 构建 | `pnpm run build:site` | 完整聚合构建 |
| 部署 | Deploy 步骤 | 发布到 GitHub Pages |

另有 `.github/workflows/ui-token-check.yml`（见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)），发布前把关 token 合规与一致性。

### 真机扫码预览

```bash
pnpm run site:preview
```

该命令走 `scripts/build_preview.py`，配合 `qrcode` 生成可扫码的局域网地址，手机访问验证移动端布局。

## 配置

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 新站产物 | `dist-docs-new/` | docs:new:build 输出 |
| 老站产物 | VitePress 默认 dist | docs:build 输出 |
| H5 产物 | `dist-h5/` | h5:build 输出 |
| H5 同步目标 | `docs-new/public/demo/` | sync-to-docs.cjs |
| VitePress 版本 | `2.0.0-alpha.2` | 预发布，注意变动 |
| 部署目标 | GitHub Pages | gh-pages.yml |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| build:site 第一步失败 | 三处一致性 | check-component-sync 校验失败，先补齐组件文档/演示 |
| 文档站预览空白 | H5 是否同步 | 需先 h5:build 复制到 public/demo |
| 老站与新站内容不同 | 用了哪个构建命令 | docs:build 是老站，docs:new:build 是新站 |
| VitePress 构建异常 | alpha 版本 | 锁文件是复现依据，升级需核验 shiki 双版本 |
| GitHub Pages 未更新 | 工作流是否成功 | 查 Actions 日志，构建失败不会部署 |

<div class="faq">
  <div class="faq-item">
    <h4>老站 docs 还维护吗？</h4>
    <p>取证时老站保留供历史对照，新增组件与新文档只进 docs-new。<code>build:site</code> 与 GitHub Pages 部署的都是新站；老站命令 <code>docs:build</code> 仅本地可用。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 H5 要同步到 public/demo 而不是外部地址？</h4>
    <p>让文档站与预览同域部署，手机预览与文档一起发布，避免跨域与额外托管。MobilePreview 组件直接加载 <code>/demo/</code>。</p>
  </div>
  <div class="faq-item">
    <h4>能把文档站部署到自建服务器吗？</h4>
    <p>可以。产物是纯静态文件（<code>dist-docs-new/</code>），丢到任意静态服务器/Nginx 即可，注意保留 <code>demo/</code> 子目录。仓库自带的是 GitHub Pages 方案。</p>
  </div>
</div>

升级与回滚见[升级与回滚](/projects/qswui/deploy/03-upgrade-and-rollback.html)；H5 细节见[H5 预览应用](/projects/qswui/guide/04-h5-preview.html)。

---
layout: DocLayout
sidebar: false
title: '05 在线组件预览'
tagline: '在文档站里直接用手机 / 平板外壳预览 42 个组件的真实 H5 演示'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: '页面局部组件 + 自包含 H5 demo 静态产物'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

本页在文档站里直接预览 Qsw UI 的组件效果。右侧（窄屏时在下方）的预览窗用一个 iframe 加载随站点一起发布的 H5 demo 静态产物 `/qswui-demo/index.html`——那是 `@qsw/demo-h5` 的完整构建结果，包含 42 个组件的真实交互演示、亮/暗/护眼三套主题与季节色板切换。

预览窗是**本页专属**的局部组件，样式全部限定在本页，不注册进站点主题，也不会出现在其他项目的文档里。它与文档站主题彼此独立：预览里切换主题/色板，只影响 iframe 内的 H5 应用，不改变本站外观。

<script setup>
import QswPreview from '../.preview/QswPreview.vue'
</script>

<qsw-preview src="/qswui-demo/index.html" />

## 核心特性

| 特性 | 说明 | 验证方式 |
| --- | --- | --- |
| 手机 / 平板双形态 | 手机 9:19.5 竖屏带状态栏与刘海，平板 4:3 横屏 | 点预览窗工具栏的手机 / 平板按钮，外壳比例随之切换 |
| 真实组件演示 | iframe 加载完整 H5 demo，42 个组件可交互、可切主题色板 | 在预览窗内点组件列表，观察按钮 / 弹窗 / 表单等真实渲染 |
| 新窗口打开 | 把 demo 单独放大，便于细看或调试 | 点工具栏「在新窗口打开」图标 |
| 复制链接 | 复制 demo 的绝对地址，便于分享或真机打开 | 点工具栏「复制」，提示「已复制」 |
| 收起 / 展开 | 预览窗可收起为小按钮，不遮挡正文 | 点关闭图标收起，点「组件预览」重新展开 |
| 页面级隔离 | 组件为本页局部引入、样式 scoped，不进站点 theme | 换到其他项目文档，不会出现该预览窗 |

## 使用场景

- **选型确认**：接入前先在预览里点一点组件，确认交互与视觉是否符合预期，再决定引入 `@qsw/ui`。
- **主题 / 色板评估**：在预览窗内切换亮/暗/护眼与季节色板，观察同一组件在不同 token 下的表现；具体 token 见 [Design Token](/projects/qswui/reference/02-design-tokens.html)。
- **组件交互核对**：对照 [组件 API](/projects/qswui/reference/01-component-api.html) 的 Props/Events，在 demo 里找到对应组件实际触发一次。

## 快速上手

### 打开预览

1. 保持本页在桌面宽屏（≥ 900px）查看，预览窗出现在正文右侧；窄屏时预览窗回到正文中，位于本节上方。
2. 默认以手机形态加载 `/qswui-demo/index.html`；首次加载需等 iframe 内的 demo JS/CSS 就位（约数百 KB）。
3. 点「平板」切换到横屏外壳，点「手机」切回。

### 在真机上看

1. 点工具栏「在新窗口打开」，地址栏即 demo 的绝对地址。
2. 点「复制」复制该地址，发送到手机浏览器打开即可查看真机效果。
3. 注意：demo 里的 remixicon 字体与部分示例图片走公网 CDN（`cdn.jsdelivr.net`、`picsum.photos`），离线环境下图标/图片可能不显示，组件本身不受影响。

### 预览不工作时的排查

| 症状 | 检查 | 处理 |
| --- | --- | --- |
| 预览窗空白 | iframe 地址是否正确、构建产物是否发布 | 确认 `docs/public/qswui-demo/index.html` 存在且随站点发布；直接访问该路径验证 |
| 组件无样式 | demo 的 CSS 没加载 | 打开浏览器开发者工具看 `qswui-demo/assets/*.css` 是否 200 |
| 图标/图片不显示 | 公网 CDN 被拦截 | 属预期（离线环境），组件功能不受影响 |
| 主题切换不生效 | 预览 iframe 与本站主题独立 | 在预览窗内部切换，外部站点主题不会同步（设计如此） |

## 配置

### 预览入口参数

组件 `<qsw-preview>` 只有一个参数：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `src` | string | `/qswui-demo/index.html` | iframe 加载的 demo 入口，相对站点根目录的绝对路径 |

修改本页 `<qsw-preview src="..." />` 的 `src` 即可指向另一个 demo 构建产物，例如上游重新构建后替换了 `public/qswui-demo/` 的内容。

### demo 产物来源

| 项 | 值 |
| --- | --- |
| 源应用 | `@qsw/demo-h5`（qsw/ui 仓库 `packages/demo-h5/`） |
| 构建方式 | `pnpm --filter @qsw/demo-h5 build`（在 qsw/ui 仓库执行） |
| 源产物目录 | `docs-new/public/demo/` |
| 本站落点 | `docs/public/qswui-demo/`（原样复制，相对路径 `./assets/` 保持不变） |
| 体积 | 约 2.5 MB，31 个文件 |

这是一份**静态快照**：上游 qsw/ui 增删组件或改样式后，本站预览不会自动同步，需重新构建 demo 并复制产物。详见[文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html)。

## 注意事项

- 本页预览的是 demo 快照，不是实时源码；组件数量、行为以复制时的构建产物为准。
- iframe 与本站不同源策略隔离，预览内的主题 / 色板状态只存在于 iframe 内，刷新本站不影响它。
- 预览组件只在本页引入，不在站点 theme 注册——这是为了不影响其他项目文档；不要在 `theme/index.js` 里全局注册它。
- 复制 demo 产物时保持目录结构与 `index.html` 里的 `./assets/` 相对引用一致，改路径会导致 JS/CSS 404。
- 预览产物随 `npm run docs:build` 自动发布（`public/` 目录原样拷贝），无需额外登记。

### FAQ

**Q：为什么预览里切主题，本站外观没变？**
A：两者刻意隔离。预览加载的是独立 H5 应用，主题状态在自己的 localStorage；本站主题由站点 theme 控制。这样才不会「改主题迁就预览」。

**Q：能扫码在真机上看吗？**
A：本站预览窗提供「复制链接 / 新窗口打开」，把地址发到手机即可。源站 qsw/ui 的 MobilePreview 有二维码弹层，本站未引入其 `qrcode` 依赖，故未内置扫码弹层。

**Q：其他项目能用这个预览窗吗？**
A：不能也不应该。组件放在本项目的 `.preview/` 下、由本页局部引入，其他项目文档不受影响。若确实需要，应在对应项目里单独引入，而不是全局注册。

# theme2 主题改造：套用 page-template.html 设计模版

## 任务要求

### 用户原始 QUERY
> 我的主题在theme2目录中，你使用我提供的设计模版，给我修改主题
（附件 `page-template.html`：方案 A（B 布局）· 工业控制台页面模板）

### 明确调整
无

### 需求清单
- r1 must/delivery：以附件 `page-template.html` 为设计基准，改造 `theme2/` 主题（VitePress 自定义主题）。
- r2 must/content_quality：详情页结构对齐模版：顶栏面包屑 → 返回链接 → 通栏 Hero 卡片（图标/编号/标题/描述/标签/按钮/四列 meta）→ 三栏（左文档树卡片 210px / 正文自适应 / 右本页目录 200px）→ 页脚；最大宽度 1240px 居中。
- r3 must/content_quality：正文内容样式对齐模版（分节标题带 01 编号 + 下边框、prose 段落、表格/代码/列表/提示条/卡片等既有 markdown 元素统一为工业电青语言）。
- r4 must/delivery：改造后站点可正常构建，全部现有文档页（8 个总览 + 子项目页 + 依赖页）与首页均不破坏；首页 Bento 保持原样。
- r5 ideal/content_quality：顶栏在详情页显示面包屑（`// projects / qsm / overview`），与模版一致；保留搜索、地区切换、主题切换。
- r6 must/delivery：交付为可直接构建的源码改动（不破坏 git 工作区既有未提交改动），并给出可视化验证证据。

## 环境理解

- 主题入口：`docs/.vitepress/theme/index.js` 薄转发到根 `theme2/index.js`；`config.mjs:5` 从 `theme2/data/projects.js` 取数据。`theme/`、`theme.bak/` 已不参与构建。
- 现状态：theme2 前几轮用「纯 CSS 数值偏移」硬凑三栏（`VPContent` margin-left、`VPSidebar` fixed left、Hero 负 margin、侧栏 padding-top:430px），脆弱且 Hero 并非真正通栏；正文仍是 VitePress 原生 VPDoc。
- VitePress 1.6.4：`VPContent` 对 `frontmatter.layout` 非 `home/page/doc/false` 时渲染 `<component :is="frontmatter.layout">`，可全局注册自定义布局组件；`Content` 从 `vitepress` 导入可用于自定义布局内渲染 markdown；`useData().page.headers` 提供当前页目录。
- 页面 data：`theme2/data/projects.js`（id/fullName/version/subprojects 等）；8 个 `docs/projects/*/index.md` 使用 `<ProjectHeader />` + frontmatter；子页/依赖页用 frontmatter（title/tagline/icon/parent/stack）并在正文首行手写「← 返回 X」链接。
- 沙箱：Linux、无 GUI；node/npx 可用，vitepress 已装；npm 网络可达（可装 playwright 做截图验证）。

## 规划及进度

### 当前计划
- [ ] 编写自定义布局 `DocLayout.vue`（返回链接 + Hero + 三栏 + `<Content/>`），配套 `DocTree.vue`（左文档树）、`DocToc.vue`（右目录 + 滚动高亮）并在 `index.js` 注册。
- [ ] `ProjectHeader.vue` 收敛为纯 Hero 组件（去掉自身容器与 back-link），总览页/子页统一复用。
- [ ] 25 个文档页 frontmatter 加 `layout: DocLayout` + `sidebar: false`；删除正文里重复的 `<ProjectHeader />` 与手写返回链接。
- [ ] `style.css` 删除旧的 VPSidebar/VPDoc 偏移 hack，写入与模版一致的三栏/卡片/正文样式；顶栏面包屑与详情页页脚对齐。
- [ ] `npm run docs:build` 构建通过；headless 浏览器截图核对总览页/子页/依赖页/首页/窄屏。

### 未解决项与下一步

## 关键证据及证据分析

- `theme2/style.css` 末尾 3 段为历史 CSS 偏移方案（`.Layout:not(.home-bento)`），需整体替换。
- `.workbuddy/memory/2026-12-10.md`：记录前几轮已确认的踩坑（不可改 VitePress display/position 类型、outline 类名、preview 缓存需重启）。

## 工具使用与问题反馈

## 中间产物与文档
# 项目使用指南

个人项目主页与文档站：集中展示桌面端、Web、移动端与命令行工具，提供面向终端用户的功能介绍、操作流程与使用示例。站点基于 VitePress 构建，静态直出、三站纯静态托管；地区分流由可选边缘函数 `/api/geo` 提供。

## 核心能力

- **项目一览**：收录 10 个项目 —— QSM 聚合音乐、Launcher 通用启动器、qsPlayer 音视频播放器、NavPanel 导航网站、inno-kit 安装包工具、qsc 身份验证器、rbump 版本管理、ui-kit（egui 组件库）、Qsw UI（Vue 3 组件库）、geoip（IP 归属地查询）。
- **首页动效**：标题打字机循环；右侧散点图标漂浮 + 鼠标磁吸；PC 端竖排狂草诗词背景幕（从右到左逐列书写、阴刻质感，仅桌面显示，尊重「减少动态」偏好）。
- **顶栏分类**：全部 / 桌面 / Web / 移动 / 工具，点击即时筛选项目卡片（详情页点击会先跳回首页）。
- **本地搜索**：VitePress 本地搜索，索引全部文档标题与正文；默认开启详细视图（结果项显示命中摘要），可切回简洁视图。
- **项目详情页**：每个项目独立页面与独立 `<title>`，涵盖功能特性、使用场景、开源协议与注意事项；头部图标、渐变背景、版本号等展示字段由 `theme/data/projects.js` 单一真源提供。
- **项目文档三栏布局**：左侧项目文档树（构建期自动扫描 `docs/projects/<id>/` 下的 Markdown，按 `guide / reference / components / deploy / dev / license` 分组）、中间正文、右侧页内 h2 目录；侧边栏固定「总览 + 子项目页 + 第三方依赖」。
- **更新日志**：`/changelog.html` 时间轴页，构建期解析仓库根 `CHANGELOG.md`（由 commits 自动生成，不手工编辑），提交链接直达 CNB。
- **全站 SEO**：每页注入 title 模板、description、相对 URL canonical、Open Graph / Twitter 卡片与 `theme-color`，构建期生成 `sitemap.xml` 与 `robots.txt`；三域名共用一套静态产物、canonical 自动指向当前站。
- **三套主题**：深色（工业电青）→ 浅色 → 暖色护眼三态循环，切换带模糊溶解过渡，偏好保存在本地 `localStorage`；代码块语法色随主题适配（关闭 VitePress 自带外观切换，使用自定义 `data-theme`）。
- **地区分流**：根据访问者所在地区提示切换国内/国外站点，选择后 7 天内不再提示；顶部也提供手动切换按钮，页脚展示 ICP 与公安备案信息。
- **自动化部署**：`.cnb.yml` 按白名单同步站点文件至 GitHub 并通知 EdgeOne 构建，`.github/workflows/deploy.yml` 构建并发布到 GitHub Pages。

## 技术栈

VitePress 1.6.4、Vue 3、Vite 8、SCSS（Dart Sass `modern-compiler`）+ CSS 变量。主题样式按 `00-tokens.scss` → `08-final.scss` 分层组织；`cleanUrls` 关闭，每个 URL 对应真实 `.html` 文件或目录索引。

## 目录结构

```
├── docs/                                  # VitePress 站点根目录
│   ├── index.md                           # 首页
│   ├── changelog.md                       # 更新日志页（<ChangeLogTimeline />）
│   ├── projects/<id>/                     # 10 个项目详情页及 guide/reference/deploy/dev/license 子文档
│   ├── public/
│   │   ├── favicon.* / beian.png          # 站点图标与备案徽章
│   │   └── icons/                         # 项目图标（*-small.png 首页卡片 / *-header.png 详情页头部）
│   └── .vitepress/
│       ├── config.mjs                     # 配置/搜索/SEO/文档树扫描/CHANGELOG 解析；引用根 theme/data/projects.js
│       └── theme/index.js                 # 薄转发层：export 根 theme/index.js
├── theme/                                 # 主题实现（独立一份，改主题只动这里）
│   ├── index.js                           # 主题入口：Layout / 组件 / 数据 / 样式
│   ├── Layout.vue                         # 顶栏/页脚/备案/地区弹窗/三主题切换
│   ├── components/                        # HomeContent / DocLayout / DocTree / DocToc / ProjectHeader /
│   │                                      # ProjectIcon / RegionPrompt / ChangeLogTimeline
│   ├── data/
│   │   ├── site.js                        # 站点信息、首页分类索引（re-export projects）
│   │   ├── projects.js                    # 项目列表纯数据（config 与页面共用）
│   │   └── ui-state.js                    # 顶栏筛选等共享 UI 状态
│   ├── fonts/                             # 精简字体声明 fonts.min.css + 竖排诗词字体子集等
│   └── src/*.scss                         # 00-tokens → 08-final 分层样式与三主题色板
├── shared/config.js                       # 域名 / CORS 白名单 / 地区码 / 备案查询真源（前后端与边缘函数共用）
├── scripts/clean-dist.mjs                 # 构建前逐文件清空 dist（配合 emptyOutDir:false）
├── icon/                                  # 文档站专用品牌图标（favicon / 192px / 原图）
├── edge-functions/api/geo.js              # EdgeOne 边缘函数：/api/geo
├── netlify/edge-functions/geo.js          # Netlify 边缘函数：/api/geo
├── netlify.toml / edgeone.json            # Netlify 与 EdgeOne 构建、缓存配置
├── .cnb.yml                               # CNB 流水线（同步 GitHub + 通知 EdgeOne）
└── .github/workflows/deploy.yml           # GitHub Actions 发布到 GitHub Pages
```

## 安装与使用

需要 Node.js `^20.19.0 || >=22.12.0`（Vite 8 要求；GitHub Actions 使用 20，EdgeOne 使用 22.21.1）。项目就在仓库根目录，无需 `--prefix`。

```bash
# 安装依赖
npm install

# 本地开发（默认 http://localhost:5173）
npm run docs:dev

# 生产构建，产物在 docs/.vitepress/dist/（前置自动执行 scripts/clean-dist.mjs 清空旧产物）
npm run docs:build

# 本地预览构建产物
npm run docs:preview
```

> `package-lock.json` 因含私有源地址不入库（`.gitignore` 已忽略，CNB 同步白名单也排除），CI 使用 `npm install` 而非 `npm ci`。
>
> `cleanUrls` 关闭，每个 URL 都是真实 `.html` 文件或目录索引（如 `/projects/qsm/`），三站纯静态、无需服务端回退。

### 内容与扩展方式

- **新增项目**：在 `theme/data/projects.js` 增加条目，图标放入 `docs/public/icons/`（首页卡片 `*-small.png`，详情页头部 `*-header.png`）；再建 `docs/projects/<id>/index.md` 及子目录文档。文档树与侧边栏由 `config.mjs` 构建期自动扫描生成，无需额外登记。
- **项目字段真源**：链接、版本、平台、类型、技术栈等以 `projects.js` 为准，构建期注入各项目页 frontmatter；详情页头部的 `headerIcon`、`headerIconLarge`、`headerIconSize`、`iconBg` 则在对应 Markdown 的 frontmatter 中独立指定。
- **更新日志**：根 `CHANGELOG.md` 由 commits 自动生成，不手工编辑；`/changelog.html` 在构建期读取并渲染。
- **文档写作**：`docs/` 下新增文章前先读仓库根目录的 `文档写作约定.md`；把本站 `theme/` 复用到其他 VitePress 站点见 `theme复用指南.md`。
- **改动同步**：新增项目、页面或面向用户的功能时，同步更新本 `README.md`；其他文件修复、开发方式或内部约定变化不需要更新。

## 部署

三站共用同一套静态产物，域名分别为 `www.qingshu.work`（国内）、`foreign.qingshu.work`（国外）、`supbose.github.io`（GitHub Pages）：

- **国内站（腾讯云 EdgeOne Makers）**：CNB 手动按钮「发布腾讯云 EdgeOne」或非 beta 的 `v*` tag 推送触发，webhook 通知 EdgeOne 按 `main` 分支构建；`edgeone.json` 指定 `npm install` + `npm run docs:build`、产物 `docs/.vitepress/dist` 及缓存头。
- **国外站（Netlify）**：GitHub `main` 推送后自动构建，`netlify.toml` 指定 `npm install && npm run docs:build`、产物 `docs/.vitepress/dist` 及缓存头。
- **GitHub Pages**：GitHub Actions 执行 `npm run docs:build` 并发布 `docs/.vitepress/dist` 到 `gh-pages` 分支。
- **GitHub 同步白名单**：`.cnb.yml` 的 `include` 仅推送 `.github/`、`docs/`、`netlify/`、`theme`、`shared/`、`scripts/`、`README.md`、`package.json`、`.gitignore`、`LICENSE`、`netlify.toml`；`scripts/` 与 `shared/` 为构建依赖，根目录 Markdown 只推 `README.md`，避免内部文档外发。
- **边缘函数**：主站用 `edge-functions/`（EdgeOne），国外站用 `netlify/edge-functions/`，路径均为 `/api/geo`，供地区分流弹窗判断访问者所在区域；域名、CORS 白名单与地区码统一由 `shared/config.js` 提供。

## 许可证

本项目采用 [MIT](./LICENSE) 许可证。

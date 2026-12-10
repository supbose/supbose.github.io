# 项目使用指南

个人项目主页与文档站：集中展示桌面端、Web、移动端与命令行工具，提供面向终端用户的功能介绍、操作流程与使用示例。站点基于 VitePress 构建，静态直出、无服务端依赖。

## 核心能力

- **项目一览**：收录 QSM 聚合音乐、Launcher 通用启动器、qsPlayer 播放器、NavPanel 导航面板、inno-kit 安装包工具、qsc 安全中心、rbump 版本管理、ui-kit 组件库等项目。
- **首页动效**：标题打字机循环；右侧散点图标漂浮 + 鼠标磁吸；PC 端竖排狂草诗词背景幕（从右到左逐列书写、阴刻质感，仅桌面显示，尊重「减少动态」偏好）。
- **顶栏分类**：全部 / 桌面 / Web / 移动 / 工具，点击即时筛选项目卡片。
- **本地搜索**：VitePress 本地搜索，索引全部文档标题与正文。
- **项目详情页**：每个项目独立页面与独立 `<title>`，涵盖功能特性、使用场景与注意事项。
- **三套主题**：深色（工业电青）→ 浅色 → 暖色护眼三态循环，切换带模糊溶解过渡，偏好保存在本地 `localStorage`；代码块语法色随主题适配。
- **地区分流**：根据访问者所在地区提示切换国内/国外站点，选择后 7 天内不再提示。
- **自动化部署**：`.cnb.yml` 同步站点文件至 GitHub，`.github/workflows/deploy.yml` 构建并发布到 GitHub Pages。

## 技术栈

VitePress 1.6.4、Vue 3、Vite 8、SCSS（Dart Sass）+ CSS 变量。主题样式按 `00-tokens.scss` → `08-final.scss` 分层组织。

## 目录结构

```
├── docs/                                  # VitePress 站点根目录
│   ├── index.md                           # 首页（Bento 网格 + 分类筛选）
│   ├── projects/<id>/index.md             # 8 个项目详情页
│   ├── public/                            # favicon + 项目图标（SVG）
│   └── .vitepress/
│       ├── config.mjs                     # 配置/搜索/版本号；引用根 theme/data/projects.js
│       └── theme/
│           └── index.js                   # 薄转发层：export 根 theme/index.js
├── theme/                                 # 主题实现（独立一份，改主题只动这里）
│   ├── index.js                           # 主题入口：Layout / 组件 / 数据 / 样式
│   ├── Layout.vue                         # 顶栏/页脚/地区弹窗/三主题切换
│   ├── components/                        # HomeContent / DocTree / ProjectHeader 等
│   ├── data/
│   │   ├── site.js                        # 站点信息唯一数据源（re-export projects）
│   │   ├── projects.js                    # 项目列表纯数据（config 与页面共用）
│   │   └── ui-state.js                    # 顶栏筛选等共享 UI 状态
│   ├── fonts/verse-calligraphy.woff2      # 首页竖排诗词字体子集（钟齐流江毛草）
│   └── src/*.scss                         # 00-tokens → 08-final 分层样式与三主题色板
├── edge-functions/api/geo.js              # EdgeOne 边缘函数：/api/geo
├── netlify/edge-functions/geo.js          # Netlify 边缘函数：/api/geo
├── netlify.toml                           # Netlify 构建与缓存配置
└── .cnb.yml                               # CNB 流水线（同步 GitHub + 通知 EdgeOne）
```

## 安装与使用

需要 Node.js 20 或以上版本（Vite 8 要求 `^20.19.0 || >=22.12.0`）。项目就在仓库根目录，无需 `--prefix`。

```bash
# 安装依赖
npm install

# 本地开发（默认 http://localhost:5173）
npm run docs:dev

# 生产构建，产物在 docs/.vitepress/dist/
npm run docs:build

# 本地预览构建产物
npm run docs:preview
```

> `package-lock.json` 因含私有源地址不入库（`.gitignore` 已忽略，CNB 同步白名单也排除），CI 使用 `npm install` 而非 `npm ci`。
>
> `cleanUrls` 关闭，每个 URL 都是真实 `.html` 文件或目录索引（如 `/projects/qsm/`），三站纯静态、无需服务端回退。

## 部署

- **国内站（腾讯云 EdgeOne Makers）**：CNB 手动按钮「发布腾讯云 EdgeOne」或非 beta 的 `v*` tag 推送触发，webhook 通知 EdgeOne 按 `main` 分支构建。
- **国外站（Netlify）**：GitHub `main` 推送后自动构建，`netlify.toml` 指定 `npm install && npm run docs:build`、产物 `docs/.vitepress/dist`。
- **GitHub Pages**：GitHub Actions 执行 `npm run docs:build` 并发布 `docs/.vitepress/dist` 到 `gh-pages` 分支。
- **边缘函数**：主站用 `edge-functions/`（EdgeOne），国外站用 `netlify/edge-functions/`，路径均为 `/api/geo`，供地区分流弹窗判断访问者所在区域。

## 许可证

本项目采用 [MIT](./LICENSE) 许可证。

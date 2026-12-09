---
title: '前端 (frontend/)'
tagline: '零框架 Vanilla TypeScript + Less，Vite 构建为面板 / 后台 / 数据库三个独立页面'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Vanilla TypeScript / Less / Vite 5'
---

[← 返回 导航网站](/projects/navpanel/)

## 介绍

NavPanel 前端源码在仓库 `frontend/` 目录，是**零运行时依赖**的 Vanilla TypeScript + Less 工程——不引入任何 UI 框架或请求库，全部交互（渲染、拖拽排序、弹窗、主题）用原生 DOM API 手写。Node 工具链（Vite / TypeScript / Less）统一挂在仓库根 `package.json` 的 devDependencies 下，包管理器为 pnpm。

构建采用「每个入口单独跑一次 `vite build`」的策略（`--mode app / admin / database`），共享模块（`src/core`、`src/shared`）被内联进各自产物而不会抽成公共 chunk，因此 `dist/html` 下是**固定文件名、数量可校验**的产物清单（当前 13 个文件），由后端 `app/main.py` 按 `/<name>` 白名单路由直接下发，并按文件 mtime 注入 `?v=` 版本号让 immutable 长缓存随构建失效。

## 核心特性

- **三页独立入口，互不依赖**：
  - `index.html` + `src/app.ts` + `styles/style.less` → 面板页：分组 / 卡片增删改、搜索、折叠、主题切换与只读图标挑选，**不加载任何管理代码**（`app.js` 约 42K，拆分前含管理代码约 64K）
  - `admin.html` + `src/app/admin.ts` + `styles/admin.less` → 后台管理页（`/admin`）：书签与配置导入导出、图标库、背景图片、会话管理、用户管理、用户组共享、审计日志、外观令牌、站点 / 账号设置
  - `database.html` + `src/database.ts` + `styles/database.less` → 数据库管理页（`/database`）：换库、备份、检查、回滚，样式与请求逻辑自带，不引用面板的 CSS/JS
- **低交互开销**：搜索防抖后只切换卡片显隐与 CSS 排序、不重建 DOM；增删改只重绘所在分组；分组折叠偏好存本地；懒渲染（`lazyRender.ts`）与本地/服务端数据对账（`reconcile.ts`）
- **主题无闪烁**：`public/theme-init.js` 保持经典同步脚本，首帧前按「个人偏好 > 站点默认」解析 auto，偏好为 auto 时监听 `prefers-color-scheme` 变化
- **外观令牌体系**：颜色 / 字号 / 圆角 / 透明度为运行时 CSS 变量（`styles/tokens.less` 的 `:root` / `[data-theme]`），管理员在后台统一配置、写入数据库、全站生效（含访客）；Less 编译期常量与 mixin（`variables.less` / `mixins.less`）由 Vite 的 `additionalData` 全局注入
- **键盘与触屏可用**：卡片聚焦 `Enter` 打开、`Shift+F10` 弹操作菜单、`Alt+↑/↓` 组内排序；触屏排序用 ↑/↓ 按钮；弹窗关闭后焦点归还触发元素
- **行为测试**：`frontend/tests/` 下 50+ 个用例，用 `node --test` + happy-dom 跑真实 DOM 行为断言（防重复提交、只读守卫、滚动锁、主题等），另有 `tsc` 双 tsconfig 类型检查作 CI 门禁

## 使用场景

- 修改面板交互、后台管理功能或数据库管理页的 UI / 逻辑后重新构建产物，供后端或 Docker 镜像搬运
- 开发调试：Vite dev server（5173）带 HMR，接口、图标、背景图统一代理到本机后端 8000
- CI / 发布前置校验：`build:html:check` 比对 `dist/html` 与 `frontend/` 源的新旧，防止带着过期前端上线

## 快速上手

```bash
# 在仓库根目录执行（Node 依赖挂在根 package.json）
npm install                 # 安装 Vite / TypeScript / Less / happy-dom（均为 devDependencies）

npm run dev:html            # 仅前端 dev server（5173，HMR）
npm run dev                 # 前后端一起起（python scripts/start.py，后端端口经 NAVPANEL_API_PORT 传给代理）

npm run build:html          # 先 typecheck，再按 app/admin/database 三次构建 → dist/html
npm run build:html:check    # 只校验产物是否与源码同步（缺失或过期 → 退出码 1）
npm run typecheck           # tsc -p frontend/tsconfig.json --noEmit
npm run typecheck:test      # 测试用例的类型检查
npm run test:frontend       # node --test frontend/tests/*.test.ts（happy-dom 真实 DOM）
```

构建收尾由 `vite.config.ts` 内置插件自检：产物清单多一个、少一个都直接构建失败。改完 `frontend/` 必须重新 `npm run build:html`，否则线上仍是旧资源；生产启动 `npm run start:html` 会先做同步校验，过期拒绝启动。

## 配置

前端无独立环境变量，关键配置集中在 `frontend/vite.config.ts`：

| 配置项 | 值 | 说明 |
|---|---|---|
| `build.outDir` | `dist/html` | 产物直接写项目根，镜像与发布包只搬运不编译 |
| `build.target` | `es2018` | 兼容性目标 |
| `build.modulePreload` | `{ polyfill: false }` | 关掉 polyfill，保证产物文件数固定 |
| `build.assetsInlineLimit` | `0` | 不内联资源，保持三页各自单 JS/CSS |
| 入口模式 | `--mode app / admin / database` | 每次只喂一个 HTML input，共享模块内联 |
| `resolve.alias` | `@` → `frontend/src` | 与 tsconfig `paths` 一致 |
| `css.preprocessorOptions.less` | `javascriptEnabled` + 全局注入 variables/mixins | 组件 less 直接用 `@space-*` / `.flex()` |
| `server.port` / `proxy` | `5173`；`/api` `/icons` `/backgrounds` → `http://127.0.0.1:${NAVPANEL_API_PORT || 8000}` | 开发时接口转发目标 |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/navpanel/deps.html)。

## 注意事项

- **产物文件名不带 hash 是刻意设计**：后端按 `/<name>` 字符串替换注入 `?v=<mtime>`；若改动 Vite 配置导致出现公共 chunk 或 hash 文件名，产物清单自检会直接失败
- **三个入口必须分开构建**：一次构建多个 input 会让 Rollup 抽出公共 chunk，破坏「固定文件清单」；共享代码以内联换结构稳定（体积略增是预期取舍）
- **`dist/html` 为空时不要挂进容器**：启用 `docker-compose.override.yml` 挂载宿主产物前必须先 `npm run build:html`，否则页面白屏
- **favicon 由脚本生成**：`scripts/gen_favicon.py` 用 Pillow 纯几何绘制（不依赖字体），改配色后需重新 `npm run build:html` 才会更新产物
- **Windows 端口保留段**：dev 脚本若遇 `WinError 10013`（端口落在 Hyper-V/WSL 保留段）会自动回退到 8100~8119 可用端口，Vite 代理同步跟随

---
layout: DocLayout
sidebar: false
title: '前端开发'
tagline: 'Vanilla TypeScript + Less：三入口分别构建、产物固定 13 个文件、靠 mtime 做版本化'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

前端是 Vanilla TypeScript + Less，由 Vite 构建成**固定文件名**的静态产物。没有框架、没有运行时依赖，改完必须重新构建才会生效——`dist/html` 里的文件就是线上内容，浏览器不做任何编译。

源码分布在 `frontend/src/`：`app.ts` 是面板入口，`app/` 下是后台模块，`database/` 是数据库页，`core/` 与 `shared/` 被三个入口共享，`styles/` 出三套页面样式加令牌与混入。

## 核心特性

- **三个入口分别构建** — 面板、后台、数据库各自一个 input，共享的 `src/core`、`src/shared` 被 inline 进各自单文件，产物名与数量因此固定。
- **产物清单固定 13 个文件** — `vite.config.ts` 的 `EXPECTED_OUTPUTS` 在构建后核对，多一个少一个都算失败。
- **文件名不带 hash** — `app/main.py` 按 `/<name>` 做字符串替换注入 `?v=<mtime>`，靠它让 `immutable` 长缓存随构建失效。
- **样式统一走 CSS 变量** — 默认令牌在 `tokens.less`，站点级覆盖由后端注入的 `--*` 令牌完成，组件里不写死颜色。
- **DOM 构造不拼字符串** — 统一用 `core/dom.ts` / `shared/dom.ts` 的辅助函数。
- **类型门禁** — TypeScript 5.9 严格模式，`tsc --noEmit`（`npm run typecheck` 与 `npm run typecheck:test`）是提交前必过的一关。
- **DOM 级测试** — `node --test` + happy-dom 构造真实 DOM，不启动后端，接口用 stub/fetch mock。
- **模块边界清晰** — `src/app/*` 是后台模块，面板**不加载**它们；三个入口只共享 `core` 与 `shared`。

### 交互约定

- **焦点管理**：弹窗打开时焦点入内，关闭后归还触发元素；
- **键盘**：`/` 聚焦搜索、`Enter` 打开卡片、`Shift+F10` 打开菜单、`Alt+↑/↓` 排序、`Esc` 关闭；
- **防重复提交**：按钮进入 busy 态，依赖固定 id（测试会检查）；
- **长按 vs 点击**：触屏长按打开菜单，避免误触打开链接（`longPressGuard`）；
- **只读收敛**：访客/共享视图隐藏所有编辑入口，而不是仅靠后端拒绝；
- **空态**：可编辑时提供“新建卡片”，只读或搜索时可“清空搜索”。

## 构建与产物

### 技术栈

| 项 | 说明 |
| --- | --- |
| 语言 | TypeScript 5.9（严格模式，`tsc --noEmit` 做类型门禁） |
| 样式 | Less 4.9 |
| 构建 | Vite 5.4，三个入口**分别构建** |
| 测试 | `node --test` + happy-dom（真实 DOM 行为） |
| 包管理 | pnpm 11（`packageManager` 字段锁定） |

### 三个入口

| 入口 | 模板 | 脚本 | 样式 |
| --- | --- | --- | --- |
| 面板 | `frontend/index.html` | `src/app.ts` → `app.js` | `src/styles/style.less` → `style.css` |
| 后台 | `frontend/admin.html` | `src/app/admin.ts` → `admin.js` | `src/styles/admin.less` → `admin.css` |
| 数据库 | `frontend/database.html` | `src/database.ts` → `database.js` | `src/styles/database.less` → `database.css` |

`public/` 下的 `theme-init.js`、`preview.html`、`preview.js`、`favicon.ico` 由 Vite 原样复制，三页共用。

### 构建命令

```bash
npm install
npm run build:html        # 依次构建 app / admin / database
npm run build:html:check  # 校验产物齐备且不比源码旧
```

### 产物清单

产物固定 13 个文件（`dist/html/`）：

```text
index.html   app.js       style.css
admin.html   admin.js     admin.css
database.html database.js database.css
theme-init.js
preview.html preview.js
favicon.ico
```

### 为什么分别构建

三个入口共享 `src/core`、`src/shared`。若一次多入口构建，Rollup 会把共享模块抽成公共 chunk，产物名和数量就不再固定。现在每次只喂一个 input，共享模块被 inline 进各自单文件，结构稳定，代价是少量体积重复。

### 产物名不能带 hash

`app/main.py` 按 `/<name>` 做字符串替换注入 `?v=<mtime>`，靠它让 `immutable` 长缓存随构建失效。**不要**在 vite 配置里开启 `[hash]` 命名，否则服务端注入失败、页面引用旧资源。

### 构建自检

`vite.config.ts` 的 `EXPECTED_OUTPUTS` 会在构建结束后核对文件清单，多一个少一个都算失败。新增页面/资源时必须同步更新：

1. `frontend/vite.config.ts` 的 `ENTRIES` / `EXPECTED_OUTPUTS`；
2. `app/main.py` 的资源清单与页面路由；
3. 本文件与[架构](/projects/navpanel/dev/01-architecture.html)的清单。

## 源码结构

```text
frontend/src/
├── app.ts                面板入口：登录/首屏/分组/卡片/搜索/拖拽/快捷键
├── app/
│   ├── admin.ts          后台入口：模块编排、权限收敛
│   ├── api.ts            接口封装
│   ├── state.ts          全局状态
│   ├── backgroundPanel.ts / bookmarkPanel.ts / iconLibrary.ts /
│   │   iconPicker.ts / sessionPanel.ts / settingsPanel.ts /
│   │   tokenPanel.ts / userPanel.ts / userGroupPanel.ts /
│   │   auditPanel.ts / configPanel.ts / itemModal.ts / sharedPanels.ts
│   ├── appearance.ts     主题/外观
│   ├── bootstrap.ts      首屏加载
│   ├── collapse.ts       分组折叠（偏好存本地）
│   ├── lazyRender.ts     懒渲染分组
│   ├── batch.ts          批量操作
│   ├── itemMove.ts       拖拽移动
│   ├── cardText.ts       卡片文案/标签
│   ├── visits.ts         访问计数
│   └── ...
├── database.ts           数据库页
├── database/             数据库页的 api/dom/format/types
├── core/                 dom、component、confirm、confirmDiscard、busy、
│                         passwordToggle、longPressGuard
├── shared/               http、storage、theme、dom
└── styles/               tokens.less、variables.less、mixins.less、
                          style.less、admin.less、database.less、
                          confirm.less、database-rules.less、database-tokens.less
```

### 命名与职责

- `src/app/*` 是后台模块，面板**不加载**它们；
- `src/core/*` 与 `src/shared/*` 被三个入口共享；
- 样式统一走 `tokens.less` 里的 CSS 变量；站点级覆盖由后端注入的 `--*` 令牌完成，不要在组件里写死颜色；
- DOM 构造统一用 `core/dom.ts` / `shared/dom.ts` 的辅助函数，避免拼接 HTML 字符串。

## 快速上手

### 开发服务器

```bash
npm run dev:html          # 只起 Vite（5173）
npm run dev               # 后端热重载 + Vite，Vite 代理 /api、/icons、/backgrounds
```

- 开发页面：<http://127.0.0.1:5173>；
- 后端实际端口通过 `NAVPANEL_API_PORT` 传给 Vite 代理（`start.py` 会处理端口回退）；
- 静态资源走根路径，`public/` 目录直接回落；
- 生产预览用 `npm run start:html`，不要用 dev server 验证生产行为。

### 改前端的完整流程

```bash
# 1) 改 TS / Less
# 2) 类型检查
npm run typecheck && npm run typecheck:test

# 3) 跑前端测试
npm run test:frontend

# 4) 构建并校验产物
npm run build:html
npm run build:html:check

# 5) 本地看效果
npm run start:html

# 6) 部署：重启服务（Docker 用 override 挂载时只需 restart）
```

**不要**只改 `dist/html` 里的产物：下次构建会被覆盖，且 `build:html:check` 会因产物比源码新/旧而报警。

### 测试

```bash
npm run test:frontend     # node --test frontend/tests/*.test.ts
npm run typecheck         # 源码类型
npm run typecheck:test    # 测试代码类型
```

测试用 happy-dom 构造真实 DOM，覆盖：

- 面板交互（排序、拖拽、批量、折叠、搜索、返回顶部）；
- 后台各模块（书签、配置、图标库、用户、用户组、审计、令牌、设置）；
- 可访问性（焦点、aria、键盘导航）；
- 启动/自动打开共享面板等纯函数逻辑。

前端测试不启动后端；接口用 stub/fetch mock。

## 配置

主题与样式令牌分三层，越靠前越优先：

| 层级 | 位置 | 生效范围 |
| --- | --- | --- |
| 个人偏好 | localStorage | 仅本机，切换只写本地，优先于站点默认 |
| 站点覆盖 | `site_settings.theme_tokens`，由服务端注入 `<script id="site-theme-data">` | 全站，对所有访问者生效 |
| 默认令牌 | `src/styles/tokens.less` | 颜色、字号、圆角、透明度等 CSS 变量默认值 |

- `theme-init.js` 是经典同步脚本，在首帧前决定明暗，避免闪烁；
- 服务端会清洗令牌：只接受 `--` 开头、值 ≤100 字符、不含 `<>{};\`，非法项静默丢弃；
- 新增令牌时同步三处：`tokens.less` → `tokenPanel` 的可编辑键 → 文档；
- 开发代理的后端端口由 `NAVPANEL_API_PORT` 传给 Vite，`start.py` 会做端口回退。

## 注意事项

| 现象 | 原因 |
| --- | --- |
| 改完页面没变 | 没重新 `build:html`，或浏览器缓存了旧 `?v=` |
| 白屏 + 控制台 404 | 产物缺文件；`build:html:check` 会指出缺哪个 |
| 构建报产物数量不符 | 新增/删除了入口或资源，未同步 `EXPECTED_OUTPUTS` |
| 样式覆盖不生效 | 用了站点令牌之外的硬编码；检查 CSS 变量与优先级 |
| 开发代理 502 | 后端没起或端口不一致；`start.py` 会自动同步 `NAVPANEL_API_PORT` |
| 类型检查过但运行报错 | DOM 查询用了不存在的 id；测试应覆盖该路径 |

- **不要改 `dist/html` 手改产物**：下次构建会被覆盖，`build:html:check` 也会报警。
- **不要开 `[hash]` 命名**：服务端注入 `?v=<mtime>` 依赖固定文件名，带 hash 会直接失效。
- **dev server 不能验证生产行为**：缓存头、`?v=` 注入、主题首帧都由后端参与，用 `npm run start:html` 或部署后的实例确认。
- **新增入口要三处同步**：`vite.config.ts`、`app/main.py`、文档清单，任一漏改都会在构建自检或运行时暴露。
---
layout: DocLayout
sidebar: false
title: '架构与请求链路'
tagline: 'FastAPI 单体 + 三个静态前端：中间件、鉴权链路、数据层与可选 Redis 的职责划分'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / TypeScript'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 是「单体 FastAPI + 三个静态前端」的结构：后端负责数据、鉴权与页面渲染，前端由 Vite 预构建成固定文件，运行时不编译。

`app/` 是唯一的常驻进程，同时承担三个角色——路由与页面渲染、SQLAlchemy 数据层（默认 SQLite，可切 MySQL / PostgreSQL）、可选 Redis（缓存、限流、令牌吊销）。`frontend/` 只产出静态资源，由后端按白名单路径下发。

请求链路是固定的单向流水线：Nginx → uvicorn（单 worker，`127.0.0.1:8000`）→ FastAPI 中间件 → 路由 → 服务层 → SQLAlchemy Session → 数据库，旁路挂可选 Redis。页面不是 SPA 路由，`/`、`/admin`、`/database`、`/preview` 各是一份独立 HTML，由服务端在渲染时注入资源版本号与主题数据。

## 核心特性

- **页面拆分而非 SPA** — 面板首屏不加载后台/管理代码，`app.js` 更小；路由简单，缓存好做。
- **产物固定文件名 + mtime 版本化** — `app/main.py` 把 HTML 里的 `/<name>` 替换成 `/<name>?v=<mtime>`，静态路由据此下发 `immutable` 长缓存，构建后自动失效。
- **预览令牌强制只读** — 路径以 `/api/` 开头、方法不是 `GET/HEAD/OPTIONS`、且带 `X-Token-Preview: 1`（或令牌签名含 `preview`）的请求由 `security_headers` 直接返回 `403`，外观预览 iframe 不会误改数据。
- **统一安全头** — `nosniff`、`X-Frame-Options`、CSP、`Referrer-Policy`、可选 HSTS；`/api/*` 一律 `no-store`，避免浏览器或代理复用旧设置。
- **无状态 JWT + 可选 Redis** — 默认零外部依赖即可运行；令牌携带 `user_id`、`ver`、`jti`，改密/禁用/吊销全部设备通过 `ver` 变化让旧令牌整体失效。
- **账号隔离靠 `user_id` 而非库表隔离** — 列表查询固定带 `user_id`，`items` 有 `(user_id, group_id, sort)` 复合索引，分页与排序在 SQL 层完成。
- **首页结果缓存 + ETag** — 缓存键取「资源 mtime + 站点标题 + 主题配置」，最多保留 8 个版本；命中 `If-None-Match` 返回 `304`。
- **主题首帧注入** — `<head>` 里插入 `<script id="site-theme-data" type="application/json">`，`theme-init.js` 是经典同步脚本，在首帧前按「个人偏好 > 站点默认」解析 `auto`，避免闪白/闪黑。
- **访客视图深拷贝过滤** — 组员视图多一次拷贝，换来不污染宿主缓存、权限变更即时生效。

## 目录与职责

```text
app/
├── main.py            应用入口：中间件、静态资源、页面路由、/api/health
├── config.py          环境变量与路径（含极简 .env 解析）
├── db.py              引擎、Session、建表、管理员初始化、旧库迁移
├── models.py          SQLAlchemy 模型
├── schemas.py         Pydantic 请求/响应模型与字段校验
├── security.py        口令哈希、JWT 签发/校验、鉴权依赖
├── cache.py           可选 Redis：面板缓存 / 图标限流 / 令牌存储 / 会话计数
├── login_guard.py     登录失败限流（进程内滑窗 + Redis 双写）
├── icons.py           favicon 抓取、SSRF 校验、缩放与缓存
├── site.py            站点设置、页脚清洗、主题令牌规范化
├── slug.py            公开地址生成/校验/历史
├── bookmarks.py       书签解析与导出（HTML/OPML/JSON/浏览器 Bookmarks）
├── config_transfer.py 完整配置的校验、导出与合并
├── db_backup.py       全库快照、验证、回滚
├── db_ops.py          备份文件命名/元数据等底层操作
├── db_transfer.py     方言间转换、SQLite 导入
├── audit.py           审计写入
├── metrics.py         进程内指标注册表
├── metric_snapshots.py 每日指标快照
├── client_ip.py       真实客户端 IP（代理头策略）
├── hsts.py            HSTS 响应头
├── logging_config.py  可选日志轮转
├── version.py         版本号来源
└── api/               路由层，按领域拆分（auth/groups/items/...）

frontend/
├── index.html / admin.html / database.html   三个页面模板
├── public/            theme-init.js、preview.html/js、favicon.ico（原样复制）
├── src/app.ts         面板入口
├── src/app/admin.ts   后台入口
├── src/database.ts    数据库页入口
├── src/app/*          admin 各模块（bookmarkPanel、iconLibrary、userPanel…）
├── src/core/*         DOM、confirm、busy、组件基类等
├── src/shared/*       http、storage、theme、dom
└── src/styles/*       tokens/variables/mixins + 三套页面样式

scripts/               启动、冒烟、Redis 自检、前端校验、发布、备份、favicon
deploy/                systemd unit、安装/卸载/向导、Nginx、证书续期
tests/                 pytest 单元/接口测试
dist/html/             Vite 构建产物（入库，镜像与发布包只搬运）
data/                  运行时数据（不入 git）
```

`app/api/` 只做参数解析与鉴权装配，业务逻辑落在同名服务模块（`site.py`、`icons.py`、`bookmarks.py`、`db_backup.py`…），便于单测直接调函数而不经 HTTP。

## 请求链路

```text
浏览器
  → Nginx（TLS / 限流 / 真实 IP）
  → uvicorn（单 worker，127.0.0.1:8000）
  → FastAPI 中间件
       ├─ IconAwareGZipMiddleware：≥1KB 响应压缩；/icons 跳过（已是图片）
       ├─ security_headers：安全头、预览令牌只读拦截、API no-store、指标记录
  → 路由
       ├─ 页面：/、/admin、/database、/preview、/u/{slug}
       ├─ API：/api/*
       └─ 静态：白名单根路径 + /icons、/backgrounds
  → 服务层（site、icons、bookmarks、db_backup…）
  → SQLAlchemy Session → SQLite/MySQL/PostgreSQL
  → 可选 Redis（缓存/限流/令牌）
```

### 中间件的两个关键行为

1. **预览令牌强制只读**：路径以 `/api/` 开头、方法不是 `GET/HEAD/OPTIONS`，且请求头带 `X-Token-Preview: 1` 或令牌签名含 `preview` → 直接 `403`。这样外观预览 iframe 不会被误操作改数据。
2. **统一安全头**：`nosniff`、`X-Frame-Options`、CSP、`Referrer-Policy`、可选 HSTS；`/api/*` 一律 `no-store`，避免浏览器/代理复用旧设置。

### 页面渲染

三个页面都不是 SPA 路由，而是独立 HTML：

| 页面 | 模板 | 资源 | 渲染 |
| --- | --- | --- | --- |
| `/` | `index.html` | `theme-init.js`、`style.css`、`app.js`、`favicon.ico` | 注入资源版本号、站点标题、主题 JSON |
| `/admin` | `admin.html` | `theme-init.js`、`admin.css`、`admin.js`、`favicon.ico` | 注入版本号与主题 |
| `/database` | `database.html` | `theme-init.js`、`database.css`、`database.js`、`favicon.ico` | 同上 |
| `/preview` | `preview.html` | `style.css`、`preview.js` | 只注入版本号，不读站点主题 |

### 静态资源版本化

- 产物文件名固定（不带 hash）：`app.js`、`style.css`、`admin.js`…；
- 服务端读取文件 `mtime`，把 HTML 里的 `/<name>` 替换为 `/<name>?v=<mtime>`；
- 静态路由对带 `?v=` 的资源下发 `immutable` 长缓存，构建后 mtime 变化自动失效；
- 旧 `/static/<name>` 路径仍兼容。

### 首页缓存与 ETag

- 首页渲染结果按「资源 mtime + 站点标题 + 主题配置」做键缓存，最多保留 8 个版本；
- 输出 `ETag`，命中 `If-None-Match` 返回 `304`；
- 标题/主题改动会改变缓存键，因此「改完设置刷新立刻变」；
- 后台页/数据库页同样注入主题并计算 ETag，保持首帧明暗一致。

### 主题注入

`<head>` 里插入 `<script id="site-theme-data" type="application/json">`，内容经转义；`theme-init.js` 是经典同步脚本，在首帧前按「个人偏好 > 站点默认」解析 `auto`，避免闪白/闪黑。

### 鉴权链路

```text
security.get_current_user
  ├─ 解析 Bearer token
  ├─ 校验签名、exp、ver == user.token_version
  ├─ 校验账号 is_active
  ├─ Redis 启用时校验 jti 未被吊销
  └─ 返回 User

security.get_admin_user → 在上面的基础上要求 is_admin
security.get_current_user_optional → 公开接口用，未登录返回 None
```

- 令牌里带 `user_id`、`ver`、`jti`；
- 改密/禁用/吊销全部设备 → `ver` 变化 → 旧令牌失效；
- 写接口永远按 token 的 `user_id` 过滤，URL 只决定读哪份面板。

### 数据层

- `db.py` 创建 Engine 与 `SessionLocal`，`get_db` 依赖负责关闭；
- `init_db()` 在启动时建表、迁移、建管理员；
- SQLite 启用 WAL；MySQL/PostgreSQL 通过 URL 切换；
- 列表查询固定带 `user_id`，`items` 有 `(user_id, group_id, sort)` 复合索引；
- 分页/排序在 SQL 层完成，避免一次性加载全表。

### 缓存与限流

| 能力 | 无 Redis | 有 Redis |
| --- | --- | --- |
| 面板首屏缓存 | 无（每次查库） | `bootstrap` / `public/panel` 缓存 30 秒，写操作立即失效 |
| 图标抓取限流 | 不限（仅 SSRF/体积限制） | 每 IP 每小时 N 次 |
| 登录失败限流 | 进程内滑窗 | 进程内 + Redis 双写，多进程共享 |
| 登出立即吊销 | 否（等过期） | 是（jti 黑名单） |
| 活跃会话数 | 不可精确统计 | 可统计 |

Redis 连接失败会提示并降级为无 Redis 模式，不阻塞启动；降级次数计入 `navpanel_redis_degraded_total`。

### 版本号

优先级：`NAVPANEL_VERSION` → 仓库根 `VERSION` → `package.json` → `0.0.0`，启动时解析一次并缓存。`/api/health` 与 `navpanel_build_info` 都使用它。

## 快速上手

### 环境要求

Python 3.11+；Node.js 与 pnpm（构建 `dist/html`，产物入库，运行时不编译）。

### 跑起这套结构

```bash
npm install && npm run build:html    # 生成 dist/html（后端只下发、不编译）
python scripts/dev.py serve          # 起后端（单 worker），默认 http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/api/health
```

- 后端代码改动需重启进程生效；前端改动需重新构建产物，流程见[前端开发](/projects/navpanel/dev/02-frontend.html)；
- 中间件、静态清单与页面路由都在 `app/main.py`，新增页面要同时改 `frontend/` 模板、这里的资源清单与路由；
- 换端口或加反代时注意真实 IP 链路：`client_ip.py` 决定取哪个头，`login_guard.py` 的限流按它计数。

## 配置

与本页结构直接相关的几项（完整表见[配置项](/projects/navpanel/reference/02-configuration.html)）：

| 项 | 作用 | 说明 |
| --- | --- | --- |
| `NAVPANEL_VERSION` | 版本号 | 优先级见「版本号」节，`/api/health` 与 `navpanel_build_info` 共用 |
| 数据库 URL | 切换方言 | 空用 SQLite；填 MySQL/PostgreSQL URL 切换，需另装驱动 |
| Redis URL | 启用缓存/限流/吊销 | 空即关闭；连接失败自动降级，不阻塞启动 |

选型判断按并发量走：单进程 SQLite 适合个人与小团队；多 worker 或多实例必须切 MySQL/PostgreSQL，并启用 Redis 承担跨进程的缓存、限流与令牌吊销。

## 注意事项

- **产物文件名不能带 hash**：服务端靠字符串替换注入 `?v=<mtime>`，一旦产物带 hash 注入就失效，页面会引用旧资源；代价是缓存失效完全依赖 mtime。
- **无 Redis 就没有强吊销**：登出后旧 token 只能等过期生效（默认 24 小时），活跃会话数也无法精确统计。
- **写接口按 token 的 `user_id` 过滤**：URL 只决定读哪份面板，不要用 URL 参数决定写入归属。
- **`/api/*` 一律 `no-store`**：反代若强行缓存设置类响应，会出现「改完设置又变回去」。
- **访客视图深拷贝是有成本的取舍**：组员视图每次多一次拷贝，换来权限变更即时生效且不污染宿主缓存。
- **账号隔离靠 `user_id`**：个人/小团队规模足够；数据量增长时先看复合索引和分页，而不是按账号拆库表。
- **页面拆分而非 SPA**：面板不加载后台/管理代码，`app.js` 更小；代价是新增页面要在模板、路由和资源清单三处同步。
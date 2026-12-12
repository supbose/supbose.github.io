---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '从进程与端口到页面资源、接口权限、数据库与日志的排查顺序与对应处置'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

排查按「从外到内」推进：先确认进程与端口，再看页面资源，再看接口与权限，最后看数据库与日志。多数故障在第一步就能定位，跳过顺序会把人引到日志里翻无关报错。

每一节按「现象 → 检查 → 处置」组织，命令可直接复制。数据库、Redis、Docker 三块有独立的判断依据，交叉出现时按先进程、后依赖的顺序看。

## 核心特性

- **进程与端口层** — 启动即退出、端口占用、Windows 保留端口段，决定服务是否真的在监听。
- **页面资源层** — `dist/html` 是否齐备新鲜、`?v=` 版本号是否命中、反代是否把静态资源转给正确后端。
- **接口与权限层** — `401` 来自口令/禁用/过期/时间偏差，`429` 来自应用层滑动窗口或 Nginx 限流，两者处置不同。
- **数据与依赖层** — SQLite 锁与损坏、迁移中断、Redis 降级、跨库转换后连接未切换。
- **自检入口** — `/api/health`、`scripts/dev.py test`、`python scripts/redis_check.py`、`/api/metrics` 四个可脚本化的判断点。

## 快速上手

先跑一轮最小自检，再按现象进入下面的分节：

```bash
curl -fsS http://127.0.0.1:8000/api/health
npm run build:html:check
python scripts/redis_check.py          # 退出码 0 通过 / 1 失败 / 2 未配置
```

- [ ] `curl /api/health` 返回 `status: ok`
- [ ] `dist/html` 齐备且 `build:html:check` 通过
- [ ] 端口未被占用，反代指向正确
- [ ] `.env` 与 systemd `Environment` 没有冲突
- [ ] 登录未触发限流
- [ ] 访客两层开关状态符合预期
- [ ] 数据库可写、磁盘有空间
- [ ] Redis（若启用）自检通过
- [ ] 最近一次升级有备份，可回滚

## 服务起不来

### 启动即退出（退出码 1）

`scripts/serve_html.py` 会在启动前校验 `dist/html`：

```text
前端产物缺失或与源码不同步，请先执行 npm run build:html
```

处理：

```bash
npm run build:html
npm run build:html:check
npm run start:html
```

发布包不含 `frontend/` 时只校验齐备，用 `--no-check` 跳过新鲜度比对。

### 端口被占用

```bash
ss -lntp | grep ':8000'
```

- `dev.py serve` 会自动结束占用者并换端口；
- `serve_html.py` 不会自动换端口，用 `--port 8001` 或停掉旧进程；
- Docker 报 `failed to bind host port`：先 `docker compose down`，再确认宿主端口未被 systemd 版占用。

### Windows `WinError 10013`

不是“端口被占用”，而是端口落在 Hyper-V/WSL 保留段：

```powershell
netsh interface ipv4 show excludedportrange protocol=tcp
```

换到保留段外端口；`npm run dev` 会自动回退到 8100+。

### 依赖问题

```bash
python -c "import fastapi, sqlalchemy, PIL, resvg_py; print('ok')"
python --version    # 必须 3.11+
```

缺依赖时重装：

```bash
pip install -c constraints.txt -r requirements.txt
```

MySQL/PostgreSQL 驱动缺失会在数据库管理页直接提示；Redis 驱动缺失则 Redis 能力不可用（不影响启动）。

## 页面白屏与资源 404

| 检查 | 命令 / 位置 |
| --- | --- |
| 产物是否存在 | `ls dist/html`，应包含 13 个固定文件 |
| 产物是否新鲜 | `npm run build:html:check` |
| 页面引用的资源 | 浏览器 Network 里 `app.js?v=...`、`style.css?v=...` 是否 200 |
| Docker override 挂载 | 宿主 `dist/html` 为空会遮盖镜像产物 → 白屏；删掉 override 或先构建 |
| 反向代理 | 静态资源是否被代理到正确后端；`proxy_pass` 是否指向 8000 |

典型原因：只改了 `frontend/` 没重新构建；或直接改 `dist/html` 后被下次构建覆盖。

## 登录与权限

### 一直 401

- 口令错误；
- 账号被禁用（`is_active=false`）；
- 令牌过期（默认 24 小时）；
- 改密/吊销全部设备后旧令牌失效；
- 系统时间偏差过大导致 JWT 校验失败。

### 一直 429

1. 应用层：同 IP + 账号 15 分钟内失败 10 次，锁定 15 分钟；
2. Nginx 层：登录 10 次/分钟，burst 5；
3. Redis 里可能残留失败计数（共享 Redis 时尤其明显）。

处理：等待窗口过期；换账号；本地测试时 `dev.py test` 默认忽略 `.env` 的 Redis，避免污染。

### 管理员看不到后台模块

- 未登录：前端跳回面板；
- 非管理员：只显示书签/配置/图标库/背景/会话/设置，用户、用户组、审计、数据库隐藏；
- 令牌来自旧权限：改权限后旧令牌立即失效，需要重新登录。

### 访客看不到面板

按顺序核对：

1. 站点 `public_mode` 是否打开（设置面板或 `GET /api/public/meta`）；
2. 账号 `allow_guest` 是否打开；
3. 是否设置了 `NAVPANEL_PUBLIC_MODE=0`（设置面板会置灰）；
4. 访问的是否为 `/u/<slug>` 且 slug 正确；
5. `strict_public_url` 是否把某些地址判为私网而置空（卡片在但地址为空）。

### 组员看到的内容比预期少

- 组的 `allow_private` / `allow_lan` 是否关闭；
- 同一宿主下命中多个组时取交集，任何一组关闭都会限制；
- 移除成员/删组立即生效，无需重新登录。

## 设置与缓存

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 改完设置刷新又变回去 | 浏览器/代理缓存了 API 响应 | API 已下发 `no-store`；检查中间代理是否强行缓存 |
| 标题/主题改了但页面没变 | 首页缓存键未变或浏览器缓存 HTML | 强制刷新；确认保存成功（看 PATCH 响应） |
| 改前端后仍是旧样式 | 没重新构建，或 `?v=` 未变化 | `npm run build:html`；确认 mtime 已更新 |
| 换端口后前端请求 502 | Vite 代理仍指向旧端口 | 用 `npm run dev`（`start.py` 会同步 `NAVPANEL_API_PORT`） |

## 图标与背景

| 现象 | 原因 |
| --- | --- |
| 自动获取失败 | 目标站点不可达、超时、图标超 512KB、页面超 256KB；或部署环境无外网 |
| 抓取返回 429 | 超过每 IP 每小时配额（Redis 启用时） |
| 上传图标 413 | 超过 512KB |
| 上传背景 413 | 超过 8MB |
| 图标库删除后卡片变字母 | 预期行为：引用回退首字母 |
| 背景图不显示 | `background_enabled=false`、不透明度 0、地址失效、Docker 未持久化 `backgrounds/` |

内网图标默认被 SSRF 防护拦截；确需抓取才设 `NAVPANEL_ALLOW_PRIVATE_ICONS=1`。

## Redis 与缓存

```bash
python scripts/redis_check.py
python scripts/dev.py redis
```

退出码：`0` 通过、`1` 连接/检查失败、`2` 未配置。

- 连接失败时启动日志会提示并降级，不影响服务；
- 降级次数看 `navpanel_redis_degraded_total`；
- 多进程下登录限流依赖 Redis 共享，单进程也能工作；
- 登出立即失效、活跃会话数统计都要求 Redis。

## 数据库与迁移

### 启动日志报迁移错误

- 先看 `journalctl -u navpanel -n 100 --no-pager` 或 `docker compose logs --tail=100`；
- 本版本只做加列/补索引/扩列宽，多数情况可先回滚代码、无需回滚库；
- MySQL DDL 隐式提交：失败后已加的列保留，下次启动补齐；
- 数据量大时 `ALTER TABLE` 较慢，**不要 kill 进程**。

### 导入/回滚提示缺列

旧快照缺新列（如 `groups.login_required`）。两种处理：

1. 用同版本旧代码恢复，再让新代码启动补列；
2. 手工补列：

```bash
sqlite3 backups/old.db "ALTER TABLE groups ADD COLUMN login_required BOOLEAN NOT NULL DEFAULT false;"
```

然后用数据库管理页「检查」确认。

### 转换成功但数据没变

转换只写目标库，当前进程仍连原库。把目标连接串写入 `NAVPANEL_DATABASE_URL` 并重启；勾选「自动更新连接配置」时旧 `.env` 会备份为 `.env.bak`。

### SQLite 锁/损坏

- `database is locked`：并发写过多或长事务；切 MySQL/PostgreSQL，或减少并发；
- 完整性检查：`sqlite3 data/navpanel.db "PRAGMA integrity_check;"`；
- 恢复：停服务 → 用备份覆盖 `navpanel.db` → 删除残留 `-wal`/`-shm` → 启动验证。

## Docker 专项

| 现象 | 处理 |
| --- | --- |
| build 失败：`COPY dist/html` 找不到 | 先在宿主 `npm run build:html` |
| 容器 healthy 但页面白屏 | override 挂载了空目录；删 override 或先构建 |
| 数据丢失 | 确认用的是命名卷而不是容器临时层；bind mount 要 `chown 10001` |
| SQLite 无法建库 | bind mount 权限不对，执行 `sudo chown -R 10001:10001 data` |
| 端口冲突 | 改 `NAVPANEL_PORT` 或停掉旧 systemd 服务 |
| 版本号不对 | 镜像里 `package.json` 版本旧；用 `NAVPANEL_VERSION` 显式注入 |

## 日志与指标

```bash
# systemd
journalctl -u navpanel -f
journalctl -u navpanel --since "10 min ago"

# Docker
docker compose logs -f --tail=200

# 应用日志文件（设置了 NAVPANEL_LOG_FILE 时）
tail -f /var/lib/navpanel/logs/navpanel.log

# 指标
curl -fsS http://127.0.0.1:8000/api/metrics -H "Authorization: Bearer $NAVPANEL_METRICS_TOKEN"
```

排查顺序建议：`/api/health` → 关键接口 → 浏览器 Network → 服务日志 → 数据库检查。

## 配置

排障会临时改动的开关集中在这里（完整表见[配置项](/projects/navpanel/reference/02-configuration.html)）：

| 变量 | 作用 | 排查时的注意点 |
| --- | --- | --- |
| `NAVPANEL_PUBLIC_MODE` | 访客强制总开关 | 设 `0` 会强制关闭并置灰面板开关，容易误判「访客看不见」 |
| `NAVPANEL_ALLOW_PRIVATE_ICONS` | 是否允许抓内网图标 | 默认 `0`；内网图标抓不到先确认这里，确需抓取才临时开 |
| `NAVPANEL_DATABASE_URL` | 数据库连接 | 转换后未重启仍连原库；驱动缺失会启动即报错 |
| `NAVPANEL_PORT` | 仅 docker-compose：宿主映射端口 | 端口冲突时改这里，别动容器内固定 8000 |
| `NAVPANEL_VERSION` | 版本号 | 镜像里 `package.json` 版本旧时显式注入 |
| `NAVPANEL_LOG_FILE` | 日志文件路径 | 留空只走 stdout；设了才看得到日志文件 |
| `NAVPANEL_METRICS_TOKEN` | `/api/metrics` 抓取令牌 | 留空则要求管理员 JWT |

## 注意事项

- **先分层，再翻日志**：`/api/health` 正常但页面白屏，问题在产物与静态资源；接口 `401`/`429` 在权限与限流；接口 `500` 才去日志和数据库。
- **「改完没变」多数是产物或缓存**：确认 `npm run build:html` 跑过，且浏览器里的 `?v=` 已变化，再怀疑代码。
- **迁移期间不要 kill 进程**：MySQL DDL 隐式提交，已加的列会保留并由下次启动补齐；强制中断只会让中断点更难判断。
- **恢复 SQLite 要连 WAL 一起处理**：停服务 → 覆盖 `navpanel.db` → 删掉残留 `-wal`/`-shm` → 启动验证，顺序反了会读到旧 WAL。
- **共享 Redis 会放大限流**：多环境共用一个 Redis 时失败计数互串，本地排查优先用 `dev.py test`（默认忽略 `.env` 的 Redis）。
- **`NAVPANEL_ALLOW_PRIVATE_ICONS` 不要常开**：它关掉的是 SSRF 防护对私网地址的拦截，排查完应恢复为 `0`。
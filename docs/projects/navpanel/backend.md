---
title: '后端服务 (app/)'
tagline: 'FastAPI + SQLAlchemy 单进程应用：REST API、鉴权、图标抓取、数据库管理与前端静态托管'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / SQLAlchemy / uvicorn'
---

[← 返回 导航网站](/projects/navpanel/)

## 介绍

NavPanel 后端是仓库 `app/` 目录下的 FastAPI 应用，以 uvicorn 单进程运行，同时承担三个角色：

- **REST API**：认证、分组 / 卡片 CRUD 与排序、书签与配置导入导出、图标抓取、用户与用户组、审计日志、数据库管理、访客公开接口、Prometheus 指标
- **数据层**：SQLAlchemy ORM，默认 SQLite（`data/navpanel.db`），可切 MySQL / PostgreSQL；每次启动 `init_db()` 自动建表、补列、建索引（幂等迁移，无需手工执行 SQL）
- **静态托管**：直接下发前端构建产物 `dist/html`（面板 / 后台 / 数据库三页 + 预览页），并按资源 mtime 注入 `?v=` 版本号配合 immutable 长缓存

应用入口为 `app/main.py`（`uvicorn app.main:app`），不提供 `/docs`、`/redoc` 与 `/openapi.json`。

## 核心特性

- **认证与会话**：口令用 PBKDF2-HMAC-SHA256（26 万轮、随机盐、常量时间比较）存储；token 为 HS256 紧凑 JWT，用 Python 标准库手写实现（不依赖 passlib / python-jose）。改密自增 `users.token_version`，旧 token 立即失效；连续登录失败 10 次锁定该 IP 15 分钟
- **多用户与共享**：账号隔离的分组 / 卡片；每账号独立公开地址 `/u/<slug>`（改地址后旧链接 302）；用户组共享——成员经宿主地址只读查看，组级浏览权控制内网地址与「仅登录」内容的可见范围，命中多组取权限交集
- **访客只读**：站点级 `public_mode` 与账号级 `allow_guest` 双层开关（默认关闭）；公开面板不输出 `lan_url`、过滤私密分组与「仅登录」卡片；地址校验分「简化（零 DNS 解析）/ 严格（并发解析全部 IP 均公网才放行）」两档
- **图标抓取**（`app/icons.py`）：httpx 手动跟随重定向且每跳复检；SSRF 防护只允许 http/https、逐 IP 判 `is_global`，内网 / 回环 / 链路本地（含 `169.254.169.254`）全拒；位图用 Pillow 缩放为 64×64 PNG，SVG 走 resvg 栅格化后落盘（杜绝存储型 XSS）；响应体积与超时受限
- **可选 Redis**（`app/cache.py`）：面板缓存（默认 30 秒、写操作即失效）、图标抓取按 IP 限流、登录令牌存储（登出立即吊销）；未配置即完全关闭，连接失败自动回退无 Redis 模式
- **数据库管理**（`app/db_transfer.py` / `db_backup.py`）：SQLite / MySQL / PostgreSQL 任意方向迁移业务表；全库快照备份（SQLite 用在线 backup API，WAL 下也一致）、结构校验与回滚（回滚前自动生成 `pre-restore-*` 安全副本）
- **可观测与安全**：`/api/metrics` 输出 Prometheus 文本指标（请求量 / 耗时直方图 / Redis 降级计数 / 构建信息）；统一下发 `X-Content-Type-Options`、`X-Frame-Options: DENY`、`Referrer-Policy` 与收紧的 CSP；HSTS 应用侧默认关闭、可配；gzip 压缩跳过图标与背景图
- **审计日志**：改密、访客开关、用户 / 用户组管理、数据库转换 / 导入 / 恢复、书签与配置导入导出、背景图删除等高影响操作留痕，仅管理员可查

## 使用场景

- 作为 NavPanel 唯一常驻进程部署：一个 uvicorn 同时提供 API 与前端页面，Docker / systemd / 源码三种方式任选
- 个人自托管：默认零外部依赖（SQLite + 无状态 JWT），单机即可运行
- 团队共享：多账号 + 用户组 + 访客只读，对外发布只读链接索引
- 生产扩展：高并发或多 worker 时切 MySQL / PostgreSQL，启用 Redis 做缓存与令牌吊销

## 快速上手

### 源码运行（Python 3.11+）

```bash
# Linux / macOS
python3 -m venv .venv && . .venv/bin/activate
pip install -c constraints.txt -r requirements.txt
NAVPANEL_ADMIN_PASSWORD='换一个强密码' uvicorn app.main:app --reload --port 8000

# Windows (PowerShell)
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -c constraints.txt -r requirements.txt
$env:NAVPANEL_ADMIN_PASSWORD='换一个强密码'
uvicorn app.main:app --reload --port 8000
```

也可用仓库自带的跨平台引导脚本（首次自动建 `.venv` 装依赖，端口被占用时先清掉旧进程）：

```bash
python scripts/dev.py serve            # 等价于 pnpm start / npm run start
python scripts/dev.py serve --redis-url redis://127.0.0.1:6379/0   # 可选启用 Redis
```

打开 <http://127.0.0.1:8000> 即登录页。首次启动在 `data/` 下创建 `navpanel.db`、`icons/` 与 `secret.key`；未设管理员口令时随机生成并写入 `data/initial_admin_password.txt`（权限 600）。前端页面需先构建产物（见 [前端子项目](/projects/navpanel/frontend.html)），或用 `npm run start:html`（即 `python scripts/serve_html.py`，启动前校验 `dist/html` 与 `frontend/` 同步，过期直接退出码 1）。

### Docker 部署

```bash
npm install && npm run build:html   # 镜像只搬运产物不编译，缺 dist/html 会 COPY 失败
cp .env.example .env                # 可不填口令，首次启动生成随机密码
docker compose up -d --build        # 宿主端口默认 10000（NAVPANEL_PORT），容器内固定 8000
docker compose logs -f navpanel
```

镜像基于 `python:3.12.16-slim`，以非 root 用户 `navpanel`（uid/gid 10001）运行，依赖单独分层，内置 `GET /api/health` 健康检查；数据落在命名卷 `navpanel-data` 的 `/app/data`。改用 bind mount 时需先 `sudo chown -R 10001:10001 data`，否则 SQLite 无法建库。

### 测试验证

```bash
python scripts/dev.py test          # 冒烟：起临时数据目录的真实服务，全链路 HTTP 断言
python -m pytest -q tests           # 单元测试（先 pip install -r requirements-dev.txt）
python scripts/dev.py redis         # 启用 Redis 前的连通性自检（缓存/限流/令牌三链路）
```

## 配置

全部走环境变量 / 项目根 `.env`（`app/config.py` 内置极简 dotenv 读取，已存在的环境变量优先），完整模板见仓库 `.env.example`，所有项都有默认值。

| 变量 | 默认值 | 说明 |
|---|---|---|
| `NAVPANEL_ADMIN_USERNAME` | `admin` | 首次启动创建的管理员账号 |
| `NAVPANEL_ADMIN_PASSWORD` | 空 | 留空则生成随机口令写入 `data/initial_admin_password.txt` |
| `NAVPANEL_SECRET_KEY` | 空 | JWT 签名密钥；留空自动生成并保存到 `data/secret.key` |
| `NAVPANEL_TOKEN_TTL_HOURS` | `24` | token 有效期（小时） |
| `NAVPANEL_DATA_DIR` | `./data` | 数据库、图标、背景图、备份目录的根 |
| `NAVPANEL_DATABASE_URL` | 空 | 空用 SQLite；填 MySQL/PostgreSQL URL 切换（需另装驱动） |
| `NAVPANEL_REDIS_URL` | 空 | 空即关闭 Redis；启用前 `pip install redis` |
| `NAVPANEL_CACHE_TTL_SECONDS` | `30` | 面板缓存秒数（仅 Redis 启用时） |
| `NAVPANEL_ICON_FETCH_LIMIT` | `30` | 每 IP 每小时图标抓取上限（仅 Redis 启用时） |
| `NAVPANEL_PUBLIC_MODE` | 空 | 访客强制总开关：留空由数据库决定；`0`/`1` 强制关闭/开启并置灰面板开关 |
| `NAVPANEL_WEB_DIR` | `./dist/html` | 前端产物目录 |
| `NAVPANEL_ALLOW_PRIVATE_ICONS` | `0` | 是否允许抓内网图标（SSRF 防护总开关，保持 0） |
| `NAVPANEL_TRUST_PROXY_HEADERS` | `0` | 反代后是否信任 `X-Real-IP` / `X-Forwarded-For` |
| `NAVPANEL_TRUSTED_PROXY_IPS` | `127.0.0.1,::1` | 可信反代直连 IP 白名单 |
| `NAVPANEL_HSTS_MAX_AGE` | `0` | 设正整数秒（如 `31536000`）才在 HTTPS 响应下发 HSTS |
| `NAVPANEL_HSTS_INCLUDE_SUBDOMAINS` | `0` | HSTS 附加 `includeSubDomains` |
| `NAVPANEL_LOG_FILE` | 空 | 留空日志只走 stdout；设路径则挂 RotatingFileHandler |
| `NAVPANEL_LOG_MAX_BYTES` / `NAVPANEL_LOG_BACKUPS` | `10485760` / `5` | 日志轮转大小与保留份数 |
| `NAVPANEL_METRICS_TOKEN` | 空 | `/api/metrics` 静态抓取 token；留空要求管理员 JWT |
| `NAVPANEL_PORT` | `10000` | 仅 docker-compose 使用：宿主映射端口 |
| `NAVPANEL_VERSION` | 空 | 留空自动读 `package.json` / 发布包 `VERSION` |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/navpanel/deps.html)。

## 注意事项

- **Python 3.11+ 是硬要求**：`requirements.txt` 固定版本的最低解释器要求；`install.sh` 按 3.13 → 3.12 → 3.11 → python3 顺序挑选解释器
- **升级前必须用 `sqlite3 .backup` 备份**：库启用了 WAL，直接复制 `navpanel.db` 会丢失未 checkpoint 的内容；`secret.key` 与 `data/backgrounds/` 也要一并备份（前者丢失全员重新登录，后者无法重建）
- **旧备份 / 旧导出不能直接回滚到新版本**：恢复前会校验快照列结构，缺新列（如 `groups.login_required`）会被拒绝，需先用旧代码恢复或手工补列
- **迁移挂在启动流程里**：`init_db()` 每次启动执行且幂等；MySQL 的 DDL 隐式提交，中途失败下次启动自动补齐剩余列，期间不要 kill 进程
- **单进程 SQLite 不适合高并发写**：多 worker 或多实例部署请切换 MySQL / PostgreSQL；未装对应驱动时设置 `NAVPANEL_DATABASE_URL` 会启动即报方言缺失
- **默认口令与初始密钥**：未设 `NAVPANEL_ADMIN_PASSWORD` 时首次启动生成随机口令并打印到日志，登录后应立即改密；`NAVPANEL_SECRET_KEY` 生产建议固定写死，否则换数据目录后全部 token 失效
- **SSRF 开关**：`NAVPANEL_ALLOW_PRIVATE_ICONS` 保持 0；反代场景需真实 IP 限流时才开 `NAVPANEL_TRUST_PROXY_HEADERS` 并配白名单，绝不信客户端伪造的转发头

---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: 'NavPanel 环境变量全表：账号密钥、路径数据库、反代 HSTS、日志与可观测性'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / SQLAlchemy'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 的配置全部来自环境变量，启动时由 `app/config.py` 读取。所有变量都有默认值，一个都不设也能跑起来；项目根目录的 `.env` 作为补充来源，完整模板见仓库 `.env.example`。

环境变量只管进程级参数：管理员账号与 JWT 密钥、数据目录与数据库 URL、可信反代与 HSTS、日志轮转、Redis 与指标抓取。站点标题、页脚、访客总开关、外观令牌、每个账号的面板偏好存在数据库里，在界面改、保存即生效；环境变量改动则需要重启服务。

## 核心特性

- **零配置可启动** — 全部变量带默认值，默认 SQLite + 无 Redis，不写任何配置即可运行
- **极简 dotenv** — 只认 `KEY=VALUE` 与 `#` 注释，已存在的环境变量优先，不覆盖
- **三种数据库后端** — 空则 SQLite；填 URL 即可切 MySQL / PostgreSQL，驱动按需安装
- **可选 Redis** — `NAVPANEL_REDIS_URL` 同时控制面板缓存（默认 30 秒）、图标抓取限流（30 次/IP/小时）与登录令牌存储
- **代理头显式放行** — 只有 `NAVPANEL_TRUST_PROXY_HEADERS` 开启且直连 IP 命中白名单，才采信 `X-Real-IP` / `X-Forwarded-For`
- **HSTS 默认关闭** — `NAVPANEL_HSTS_MAX_AGE` 为 `0` 时不下发 `Strict-Transport-Security`，正整数字秒才在确认 HTTPS 的响应上加
- **日志轮转** — 设 `NAVPANEL_LOG_FILE` 后给 `app.*` 挂 `RotatingFileHandler`，单文件 10 MB、保留 5 份，stdout 仍保留
- **版本号读取链** — `NAVPANEL_VERSION` 留空时按 `VERSION` → `package.json` → `0.0.0` 顺序读取

## 配置项

#### 账号与密钥

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_ADMIN_USERNAME` | `admin` | 首次启动创建的管理员账号；库里已有同名账号时不覆盖 |
| `NAVPANEL_ADMIN_PASSWORD` | 空 | 首次启动的管理员口令；留空则随机生成，写入 `<数据目录>/initial_admin_password.txt`（600）并打印日志 |
| `NAVPANEL_SECRET_KEY` | 空 | JWT 签名密钥；留空则自动生成并写入 `<数据目录>/secret.key` |
| `NAVPANEL_TOKEN_TTL_HOURS` | `24` | 令牌有效期（小时） |

#### 路径与数据库

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_DATA_DIR` | `./data` | 数据目录：库、图标、背景、导入导出、备份、`secret.key` |
| `NAVPANEL_DB_PATH` | `<数据目录>/navpanel.db` | SQLite 文件路径；设置 `NAVPANEL_DATABASE_URL` 时被忽略 |
| `NAVPANEL_DATABASE_URL` | 空 | 空则用 SQLite；可填 `mysql+pymysql://...` 或 `postgresql+psycopg://...` |
| `NAVPANEL_WEB_DIR` | `./dist/html` | 前端产物目录；相对路径按项目根目录解析 |

SQLite 绝对路径在 URL 里要写四个斜杠：`sqlite:////app/data/navpanel.db`（Docker 场景）。

#### 访客与外观

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_PUBLIC_MODE` | 空 | 访客总开关三态：空=由数据库决定（默认关闭）；`1`=强制开启；`0`=强制关闭。强制值会让设置面板开关置灰，需重启生效 |
| `NAVPANEL_ALLOW_PRIVATE_ICONS` | `0` | 是否允许抓取内网图标。默认关闭，这是 SSRF 防护总开关，一般不要打开 |

#### 反向代理与网络

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_TRUST_PROXY_HEADERS` | `0` | 是否信任 `X-Real-IP` / `X-Forwarded-For`；默认只认直连 IP，绝不相信客户端伪造的转发头 |
| `NAVPANEL_TRUSTED_PROXY_IPS` | `127.0.0.1,::1` | 可信反代直连 IP 白名单，逗号分隔；仅当直连 IP 命中且上面的开关开启时才读转发头 |
| `NAVPANEL_PORT` | `8000` | 仅 docker compose 使用：宿主机映射端口；容器内固定 8000 |

#### HSTS

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_HSTS_MAX_AGE` | `0` | 应用侧 HSTS 兜底；正整数秒数（如 `31536000`）才在确认 HTTPS 的响应上下发 `Strict-Transport-Security`；非法值按 0 处理 |
| `NAVPANEL_HSTS_INCLUDE_SUBDOMAINS` | `0` | 是否附加 `includeSubDomains`；仅 max-age 开启时生效，确认所有子域都走 HTTPS 再开 |

反代终止 TLS 时，需同时开启 `NAVPANEL_TRUST_PROXY_HEADERS` 并把代理直连 IP 加入白名单，应用才会认 `X-Forwarded-Proto: https`。若 Nginx/Caddy 已配 HSTS，保持应用侧关闭，不要两边重复下发。

#### 日志

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_LOG_FILE` | 空 | 可选的应用日志文件路径；留空时 `app.*` 日志只走 stdout |
| `NAVPANEL_LOG_MAX_BYTES` | `10485760` | 单文件上限（10MB），仅设置 `NAVPANEL_LOG_FILE` 时生效 |
| `NAVPANEL_LOG_BACKUPS` | `5` | 保留备份数，非正数按 1 份处理 |

设置后给 `app.*` 日志额外挂 `RotatingFileHandler`（`navpanel.log.1`…），stdout 仍保留；不接管 uvicorn 访问日志与 root logger，避免破坏 journald / 容器采集。systemd 下路径应位于 `ReadWritePaths` 授权的目录内。

#### 可观测性与版本

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_METRICS_TOKEN` | 空 | `/api/metrics` 的静态抓取 token；留空则要求管理员 JWT |
| `NAVPANEL_VERSION` | 空 | 显式覆盖版本号；留空时按 `VERSION` 文件 → `package.json` → `0.0.0` 顺序读取 |
| `NAVPANEL_CACHE_TTL_SECONDS` | `30` | 面板缓存秒数，仅 Redis 启用时生效 |
| `NAVPANEL_ICON_FETCH_LIMIT` | `30` | 每 IP 每小时图标抓取上限，仅 Redis 启用时生效 |
| `NAVPANEL_REDIS_URL` | 空 | 空即关闭 Redis；填 `redis://host:6379/0` 启用缓存、限流与令牌存储 |

#### 存数据库的站点级与账号级配置

以下配置不在环境变量里，存数据库、在界面修改，保存后立即生效：

| 配置 | 表/字段 | 谁能改 |
| --- | --- | --- |
| 站点标题、页脚 | `site_settings.title` / `footer_text` | 管理员 |
| 站点访客总开关 | `site_settings.public_mode` | 管理员（可被环境变量强制） |
| 默认明暗主题 | `site_settings.default_theme` | 管理员 |
| 外观令牌（明暗两套 CSS 变量） | `site_settings.theme_tokens` | 管理员 |
| 账号访客开关 | `users.allow_guest` | 本人 |
| 搜索框、顶栏、卡片布局/列数、弹窗形态 | `users.show_search` 等 | 本人 |
| 背景图、不透明度、开关 | `users.background_image` 等 | 本人 |
| 公开地址 | `users.public_slug` | 本人或管理员 |
| 严格地址校验 | `users.strict_public_url` | 本人 |

这些项保存后立即生效，无需重启；多进程部署也能立即读到（每次请求查库）。

#### 典型组合

生产（单机）：

```bash
NAVPANEL_ADMIN_USERNAME=admin
NAVPANEL_ADMIN_PASSWORD=<强口令>
NAVPANEL_TRUST_PROXY_HEADERS=1
NAVPANEL_TRUSTED_PROXY_IPS=127.0.0.1,::1
NAVPANEL_METRICS_TOKEN=<长随机串>
# HSTS 交给 Nginx，应用侧保持 0
```

多进程 / 高并发：

```bash
NAVPANEL_DATABASE_URL=postgresql+psycopg://navpanel:pass@db:5432/navpanel
NAVPANEL_REDIS_URL=redis://redis:6379/0
```

本地试跑：

```bash
# 什么都不设即可：SQLite + 无 Redis + 随机初始口令
python scripts/dev.py serve
```

## .env 解析规则

启动时读取项目根目录的 `.env`（`app/config.py` 的 `_load_dotenv`）：

- 只支持 `KEY=VALUE` 与 `#` 注释
- 已存在的环境变量优先，`.env` 不会覆盖它
- 值两端的单/双引号会被去掉
- 不支持 `export`、变量插值、多行值

优先级从高到低：进程环境变量 / systemd `Environment=` > `.env` > 代码默认值。改动 `.env` 后需要重启服务；只改数据库里的设置（站点标题、访客开关、外观令牌等）不需要重启。

## 数据目录

```text
<NAVPANEL_DATA_DIR>/
├── navpanel.db                   # SQLite 主库（WAL 模式，另有 .db-wal/.db-shm）
├── secret.key                    # JWT 签名密钥（未显式配置时）
├── initial_admin_password.txt    # 随机初始口令（未显式配置时，首次启动）
├── icons/                        # 图标缓存（内容哈希命名）
├── backgrounds/                  # 上传的背景图
├── exports/                      # 数据库管理页导出的 SQLite
├── imports/                      # 数据库管理页上传待导入的 SQLite
└── backups/                      # 全库快照 + 同名 .json 元数据
```

- 图标与背景是文件，不进数据库；备份/迁移时要单独拷贝
- `secret.key` 丢失只会让所有人重新登录，不丢数据；`backgrounds/` 是用户上传内容，无法重建
- 删除整个数据目录等于重置系统

## 可选依赖

默认只依赖 SQLite。额外能力按需安装，不配置就不会导入对应依赖：

| 能力 | 配置变量 | 需安装 | 示例 |
| --- | --- | --- | --- |
| MySQL | `NAVPANEL_DATABASE_URL` | `pip install pymysql` | `mysql+pymysql://user:pass@127.0.0.1:3306/navpanel?charset=utf8mb4` |
| PostgreSQL | `NAVPANEL_DATABASE_URL` | `pip install "psycopg[binary]"` | `postgresql+psycopg://user:pass@127.0.0.1:5432/navpanel` |
| Redis | `NAVPANEL_REDIS_URL` | `pip install redis` | `redis://127.0.0.1:6379/0` |

Redis 连接失败时启动日志会提示并回退为无 Redis 模式，不影响服务启动。高并发或多进程部署建议改用 MySQL/PostgreSQL：SQLite 的锁粒度不适合大量并发写。

## 注意事项

配置不生效时的常见成因：

| 现象 | 原因 |
| --- | --- |
| 改了 `.env` 不生效 | 同名环境变量已在 shell/systemd 里存在，优先级更高；`systemctl show navpanel -p Environment` 可核对 |
| MySQL 启动报找不到方言 | 没装 `pymysql`；或 URL 写成 `mysql://` 而不是 `mysql+pymysql://` |
| 访客开关置灰 | 设置了 `NAVPANEL_PUBLIC_MODE=0/1`，环境变量强制覆盖 |
| 日志文件没生成 | 没设 `NAVPANEL_LOG_FILE`；路径父目录不可写；systemd 下目录不在 `ReadWritePaths` |
| 限流把所有人算成同一个 IP | 反代场景没开 `NAVPANEL_TRUST_PROXY_HEADERS` 或白名单没包含代理 IP |
| 版本号永远是旧的 | 镜像里没带 `package.json` / `VERSION`，且没设 `NAVPANEL_VERSION` |
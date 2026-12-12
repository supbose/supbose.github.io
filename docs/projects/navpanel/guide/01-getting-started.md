---
layout: DocLayout
sidebar: false
title: '安装与首次启动'
tagline: '三种启动方式把 NavPanel 跑起来，首次启动生成管理员账号与数据目录'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / SQLAlchemy / Node.js + pnpm'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 后端是 Python 3.11+ 的 FastAPI + uvicorn 应用，前端是 Node.js + pnpm 构建出的静态产物，数据默认落在 SQLite。装完即用：源码启动、Linux 一键脚本、Docker 三种形态分别覆盖本机试用、生产常驻与容器化部署；首次启动自动建表、生成管理员账号与初始口令，之后只需登录。

后端依赖来自 `requirements.txt`（FastAPI、uvicorn、SQLAlchemy、httpx、Pillow、resvg-py、python-multipart），传递依赖由 `constraints.txt` 锁定。前端只在需要改界面或打镜像时才装 Node 侧依赖，`packageManager` 固定为 `pnpm@11.20.0`。

源码启动默认监听 `8000`，Docker 默认从宿主 `10000` 进入，两种形态的数据都落在各自的数据目录（Docker 为命名卷 `navpanel-data` 的 `/app/data`）。形态分工是：源码方式用于本机与开发调试，`install.sh` 面向 Linux 生产机（systemd 常驻），Docker 用于容器化部署与迁移。数据库、缓存与反向代理的完整参数见[配置项](/projects/navpanel/reference/02-configuration.html)。

## 核心特性

- **Python 3.11+ 是硬要求** — `requirements.txt` 固定了版本，低于 3.11 无法安装
- **页面由产物驱动** — 前端产物由 `npm run build:html` 产出到 `dist/html`；`npm run start:html` 即 `python scripts/serve_html.py`，启动前校验产物是否齐备、新鲜
- **SQLite 零依赖默认** — 无需安装数据库；可选 MySQL / PostgreSQL，见[配置项](/projects/navpanel/reference/02-configuration.html)
- **Redis 可选** — 不配置即关闭面板缓存、图标限流与令牌存储
- **幂等建库** — `app/db.py` 启动时 `create_all()` 建表并执行迁移函数补齐旧库缺列与索引，重复启动不会重复加列
- **随机初始口令** — 未设 `NAVPANEL_ADMIN_PASSWORD` 时生成随机口令，写入权限 600 的文件；`install.sh` 安装结束只提示位置，不回显明文
- **端口自愈** — `dev.py serve` 优先使用 `PORT` 或 `8000`，该端口不可绑定时自动改用 `8100~8119` 中第一个可用端口
- **一键安装即升级** — 再次执行同一条安装命令即升级：代码与依赖更新、服务重启，`.env` 与数据目录保留
- **版本可核对** — `/api/health` 返回 `status`/`version`/`public_mode`/`database`/`redis`，`version` 有明确取值优先级

## 使用场景

- **本机试用与前端开发**：源码启动后端，`pnpm dev` 起后端热重载 + Vite 开发服务器（5173）
- **Linux 生产机常驻**：`install.sh` 建系统用户、装 venv、写 `.env`、装 systemd 单元并自检，只监听 `127.0.0.1:8000`
- **容器化部署与迁移**：docker compose 起容器，数据落在命名卷 `navpanel-data` 的 `/app/data`
- **升级与回归**：重复执行安装命令升级，或用 `python scripts/dev.py test`、`python scripts/smoke.py` 做链路自检
- **上线前核对版本**：用 `/api/health` 的 `version` 确认线上跑的是不是新版本

## 快速上手

### 环境要求

| 用途 | 要求 | 说明 |
| --- | --- | --- |
| 运行后端 | Python **3.11+** | `requirements.txt` 固定了版本，低于 3.11 无法安装 |
| 构建前端 | Node.js + pnpm（`packageManager: pnpm@11.20.0`） | 只在需要改前端或打镜像时使用 |
| 数据库 | SQLite（默认，无需安装） | 可选 MySQL / PostgreSQL，见[配置项](/projects/navpanel/reference/02-configuration.html) |
| 缓存（可选） | Redis | 不配置即关闭面板缓存、图标限流与令牌存储 |

### 源码启动

```bash
# 1) 创建虚拟环境并安装依赖
python3 -m venv .venv
. .venv/bin/activate            # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2) 构建前端产物（首次必须，之后改过 frontend/ 也要重建）
npm install
npm run build:html

# 3) 启动生产形态（无热重载，启动前校验产物是否齐备/新鲜）
npm run start:html              # 等价 python scripts/serve_html.py
```

打开 <http://127.0.0.1:8000>。也可以用跨平台入口：

```bash
pnpm start        # = python scripts/dev.py serve，自动建 .venv、装依赖、清理端口占用
pnpm dev          # = python scripts/start.py，后端热重载 + Vite 开发服务器（5173）
```

`dev.py serve` 会优先使用 `PORT` 或 `8000`；该端口不可绑定时自动改用 `8100~8119` 中第一个可用端口。开发场景访问 `http://127.0.0.1:5173`（Vite），`/api`、`/icons`、`/backgrounds` 由 Vite 代理到后端。

### Linux 一键安装（systemd）

生产机推荐用发布包里的 `install.sh`，它会建系统用户、装 venv、写 `.env`、装 systemd 单元并自检：

```bash
curl -fsSL <install.sh 地址> | tr -d '\r' | sudo bash
```

- 默认安装目录 `/opt/navpanel`，数据目录 `/var/lib/navpanel`，只监听 `127.0.0.1:8000`
- 不传口令时随机生成，写入权限 600 的 `.env`，安装结束只提示位置，不回显明文
- 再次执行同一条命令即升级：代码与依赖更新、服务重启，`.env` 与数据目录保留
- 参数、交互向导、卸载与定时备份见 [systemd 与一键安装](/projects/navpanel/deploy/02-systemd-and-one-click.html)

### Docker / docker compose

```bash
# 镜像不编译前端，构建前必须先在宿主机产出 dist/html
npm install
npm run build:html

cp .env.example .env            # 可选：填 NAVPANEL_ADMIN_PASSWORD
docker compose up -d --build
docker compose logs -f navpanel
```

默认访问 <http://127.0.0.1:10000>，数据落在命名卷 `navpanel-data` 的 `/app/data`。详见 [Docker 部署](/projects/navpanel/deploy/01-docker.html)。

### 首次启动会生成什么

首次启动时 `app/db.py` 会按顺序做三件事：

1. `create_all()` 建表（`users`、`groups`、`items`、`icon_assets`、`site_settings`、`audit_logs`、`user_slug_history`、`user_groups`、`user_group_members`、`metric_snapshots` 等）
2. 执行迁移函数补齐旧库缺少的列与索引（幂等，重复启动不会重复加列）
3. 如果 `NAVPANEL_ADMIN_USERNAME`（默认 `admin`）对应的账号不存在，创建管理员，并分配一个随机公开地址

同时在数据目录生成：

```text
data/
├── navpanel.db                 # SQLite 数据库（WAL 模式，另有 .db-wal / .db-shm）
├── secret.key                  # JWT 签名密钥（未设置 NAVPANEL_SECRET_KEY 时自动生成）
├── initial_admin_password.txt  # 未提供口令时生成的随机初始口令（权限 600）
├── icons/                      # 抓取/上传的图标缓存（内容哈希命名）
├── backgrounds/                # 上传的整页背景图
├── exports/                    # 数据库管理页导出的 SQLite 文件
├── imports/                    # 数据库管理页上传待导入的 SQLite 文件
└── backups/                    # 全库快照（含回滚前安全副本）
```

> 删除整个 `data/` 等于重置系统（库、密钥、图标、背景全部丢失）。只想重置口令不要删目录，改用后台重置或改密功能。

### 第一次登录

- 账号：`NAVPANEL_ADMIN_USERNAME`，默认 `admin`
- 口令：设置了 `NAVPANEL_ADMIN_PASSWORD` 就用它；否则首次启动随机生成，可从两处拿到
  - 文件：`data/initial_admin_password.txt`（Docker 在容器 `/app/data/...`，可 `docker compose exec navpanel cat /app/data/initial_admin_password.txt`）
  - 启动日志：`journalctl -u navpanel`（systemd）或 `docker compose logs`（容器）
- 登录后立刻去「⚙ 面板设置 → 工具 → 修改密码」改掉初始口令；改密会让所有已签发的旧 token 立即失效

未登录时首页是登录页。需要让未登录访客只读浏览，必须在「⚙ 面板设置 → 访客 → 站点信息」打开「允许未登录访客访问」（站点级），且账号级开关保持开启，详见 [访客、共享与用户管理](/projects/navpanel/guide/05-visitors-and-sharing.html)。

### 确认服务正常

```bash
# 健康检查：返回 status/version/public_mode/database/redis
curl -fsS http://127.0.0.1:8000/api/health

# 完整链路冒烟（会自动起一个临时数据目录的服务，测试完保持运行）
python scripts/dev.py test

# 只测已运行的服务（Docker 默认端口 10000）
python scripts/smoke.py http://127.0.0.1:10000
```

`/api/health` 返回示例：

```json
{"status": "ok", "version": "3.1.13", "public_mode": false, "database": "sqlite", "redis": false}
```

`version` 的取值优先级：`NAVPANEL_VERSION` 环境变量 → 仓库根 `VERSION` 文件 → `package.json` → `0.0.0`。

## 配置

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_ADMIN_USERNAME` | `admin` | 首次启动要创建的管理员账号名；账号不存在时创建并分配随机公开地址 |
| `NAVPANEL_ADMIN_PASSWORD` | 空 | 留空则生成随机口令，写入 `data/initial_admin_password.txt`（权限 600）并打印到启动日志 |
| `NAVPANEL_SECRET_KEY` | 空 | JWT 签名密钥；未设置时自动生成并保存为 `data/secret.key` |
| `NAVPANEL_VERSION` | 空 | 版本号覆盖；留空按 `VERSION` → `package.json` → `0.0.0` 回退 |
| `PORT` | `8000` | 源码启动的监听端口；`dev.py serve` 在端口不可绑定时改用 `8100~8119` |

各形态的默认入口：

| 形态 | 默认入口 | 说明 |
| --- | --- | --- |
| 源码 / `dev.py serve` | `http://127.0.0.1:8000` | 端口冲突时自动换到 `8100~8119` |
| 开发（Vite） | `http://127.0.0.1:5173` | `/api`、`/icons`、`/backgrounds` 代理到后端 |
| systemd | `127.0.0.1:8000` | 只监听回环地址 |
| Docker | `http://127.0.0.1:10000` | 宿主端口映射到容器内 `8000` |

## 注意事项

启动失败时按现象定位：

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 页面 404 / 白屏 | `dist/html` 是否已构建、是否包含 `index.html`、`app.js`、`style.css` | 缺产物先跑 `npm run build:html` |
| 启动即退出（码 1） | `scripts/serve_html.py` 的产物校验失败 | 先 `npm run build:html`；发布包不带源码时加 `--no-check` |
| 端口被占用 | `ss -lntp \| grep ':8000'` | `dev.py serve` 会自动清理占用并换端口 |
| Windows `WinError 10013` | 端口是否落在 Hyper-V/WSL 保留段 | 改用 8100+ 或保留段外端口 |
| 登录一直 429 | 同一 IP + 账号 15 分钟内失败 10 次被锁 | 等待窗口过期或换账号/IP |
| 修改前端后页面没变 | 是否重新执行 `npm run build:html` | 或浏览器缓存了旧 `?v=` 资源 |

<div class="faq">
  <div class="faq-item">
    <h4>能不能只删 data/ 里的数据库重置系统？</h4>
    <p>不要删整个 <code>data/</code>：库、<code>secret.key</code>、图标、背景会一起丢失。只想重置口令不要删目录，改用后台重置或改密功能。</p>
  </div>
  <div class="faq-item">
    <h4>Docker 部署为什么必须先在宿主机构建前端？</h4>
    <p>镜像不编译前端，只搬运宿主机产出的产物，所以构建前必须先执行 <code>npm run build:html</code>。</p>
  </div>
  <div class="faq-item">
    <h4>升级后 .env 和数据还在吗？</h4>
    <p>在。再次执行同一条安装命令只更新代码与依赖并重启服务，<code>.env</code> 与数据目录保留。</p>
  </div>
</div>

更多场景见 [故障排查](/projects/navpanel/dev/04-troubleshooting.html)。
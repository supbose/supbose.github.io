---
layout: DocLayout
sidebar: false
title: 'Docker 部署'
tagline: '镜像只做运行不做编译：先构建 dist/html，compose 起容器、命名卷存数据，含迁移与备份'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

Docker 部署由仓库根目录的 `Dockerfile` 与 `docker-compose.yml` 承担。镜像只做运行，不做前端编译：`dist/html` 必须先在宿主机构建好，镜像的 runtime 阶段直接 `COPY` 它，缺产物就在 build 阶段失败。

关键默认值：宿主端口 `10000`（由 `NAVPANEL_PORT` 覆盖）、容器内固定 `8000`、数据落在命名卷 `navpanel-data` 的 `/app/data`、进程以非 root 用户 `navpanel`（uid/gid `10001`）运行、健康检查为 `GET /api/health`。`frontend/` 与 `node_modules/` 已在 `.dockerignore` 中排除，不进入构建上下文。

## 核心特性

- **产物外置构建** — 镜像不编译前端，`dist/html`（13 个固定文件）先由宿主 `npm run build:html` 产出；配合 `.dockerignore` 排除源码目录，构建上下文只带运行所需
- **端口固定 10000 → 8000** — `ports: "${NAVPANEL_PORT:-10000}:8000"`，容器内端口不可随环境变量变动
- **命名卷存数据** — `navpanel-data:/app/data`，`--build` 重建容器不丢数据库与图标
- **非 root 运行** — 容器内以 uid/gid `10001` 的 `navpanel` 用户运行，bind mount 目录需先改属主
- **内置健康检查** — 镜像自带 `GET /api/health` 探针，`docker ps` 的 STATUS 显示 `healthy`，也可用 <code v-pre>docker inspect --format '{{.State.Health.Status}}' navpanel</code> 直接读
- **宿主产物可覆盖** — `docker-compose.override.yml` 只读挂载宿主 `./dist/html`，改前端只重启容器、不重建镜像
- **镜像标签可切换** — compose 的 `image` 为 `.../navpanel:${NAVPANEL_IMAGE_TAG:-local}`，本地 `--build` 用 `local` 标签，拉发布镜像显式传 `NAVPANEL_IMAGE_TAG=<发布版本>`

## 使用场景

- **单机自托管**：一次构建镜像长期运行，数据只留在命名卷里，升级时只换镜像
- **前端迭代频繁**：用 override 挂载宿主 `dist/html`，改完前端 `docker compose restart navpanel` 即可，不必重建镜像
- **从 systemd 迁移**：在旧环境做一致性备份，把库、`icons/`、`backgrounds/` 拷进命名卷
- **两套部署并存评估**：systemd 数据在 `/var/lib/navpanel`，Docker 数据在命名卷，互不影响，可先并行再切换

## 快速上手

宿主需要 Docker 与 `docker compose`；构建前端产物另需 Node.js 与 npm。

### 构建前置

```bash
npm install
npm run build:html          # 产物写入 dist/html（13 个固定文件）
```

镜像的 runtime 阶段会 `COPY dist/html`；缺少产物会直接 build 失败（`COPY` 找不到源），不会在镜像内兜底编译。

### compose 启动

```bash
cp .env.example .env        # 可选：填 NAVPANEL_ADMIN_PASSWORD
docker compose up -d --build
docker compose logs -f navpanel
```

默认访问 <http://127.0.0.1:10000>：

- `ports: "${NAVPANEL_PORT:-10000}:8000"`，容器内固定 8000；
- 数据卷 `navpanel-data:/app/data`，容器重建不丢库；
- 容器内以非 root 用户 `navpanel`（uid/gid `10001`）运行；
- 健康检查 `GET /api/health`，`docker ps` 的 STATUS 会显示 `healthy`。

### 不用 compose 的等价命令

```bash
docker build -t navpanel:latest .

docker run -d --name navpanel -p 10000:8000 \
  -e NAVPANEL_ADMIN_PASSWORD='换一个强密码' \
  -v navpanel-data:/app/data \
  navpanel:latest
```

- 用 bind mount（`./data:/app/data`）时先 `sudo chown -R 10001:10001 data`，否则 SQLite 无法建库；
- 健康检查已内置，<code v-pre>docker inspect --format '{{.State.Health.Status}}' navpanel</code> 可查；
- 数据目录、`NAVPANEL_DB_PATH` 已在 Dockerfile 固定为 `/app/data`，改路径要同时改 `ENV` 与挂载。

### 备份与恢复

镜像里没有 `sqlite3` CLI，用容器内 Python 调同一个 `.backup()` 接口：

```bash
# 一致性备份（WAL 下也安全）
docker compose exec navpanel python -c "import sqlite3; s=sqlite3.connect('/app/data/navpanel.db'); d=sqlite3.connect('/app/data/backup.db'); s.backup(d); d.close(); s.close()"
docker compose cp navpanel:/app/data/backup.db "./backups/navpanel-$(date +%F-%H%M).db"
docker compose exec navpanel rm /app/data/backup.db

# 整个数据卷打包
docker run --rm -v navpanel-data:/data -v "$PWD":/backup alpine \
  tar czf /backup/navpanel-data.tgz -C /data .
```

也可以用数据库管理页的「立即备份」，快照落在卷内 `backups/`，再 `docker compose cp` 取出。

### 升级

```bash
git pull                          # 或解压新版本源码
npm install && npm run build:html # 前端产物随镜像
docker compose up -d --build
docker compose ps                 # 等 STATUS 变成 healthy
curl -fsS http://127.0.0.1:10000/api/health
```

- 升级前先做一次全库备份；
- 命名卷里的数据不会被 `--build` 覆盖；
- 只改了前端且启用了 override：`npm run build:html && docker compose restart navpanel`；
- 迁移在启动时自动执行，`docker compose logs -f` 可看到。

### 从 systemd 迁移到 Docker

两套部署默认各自独立：systemd 数据在 `/var/lib/navpanel`，Docker 数据在命名卷 `navpanel-data` 的 `/app/data`。需要迁移时：

```bash
# 1) 在旧环境做一致性备份
sudo -u navpanel sqlite3 /var/lib/navpanel/navpanel.db ".backup '/tmp/navpanel.db'"

# 2) 拷进卷（先起一个临时容器）
docker run --rm -v navpanel-data:/data -v /tmp:/src alpine \
  sh -c 'cp /src/navpanel.db /data/ && chown -R 10001:10001 /data'

# 3) 图标与背景也要一起拷
docker run --rm -v navpanel-data:/data -v /var/lib/navpanel:/src alpine \
  sh -c 'cp -r /src/icons /src/backgrounds /data/ 2>/dev/null; chown -R 10001:10001 /data'
```

然后启动容器并确认 `/api/health`。若旧库缺列，启动时会自动补齐。

## 配置

### compose 环境变量

`docker-compose.yml` 已把常用项透传进容器，默认值写在 `${VAR:-default}` 里：

| 变量 | compose 默认 | 说明 |
| --- | --- | --- |
| `NAVPANEL_ADMIN_USERNAME` | `admin` | 首次建号 |
| `NAVPANEL_ADMIN_PASSWORD` | 空 | 留空则随机生成 |
| `NAVPANEL_SECRET_KEY` | 空 | 留空则持久化到数据卷 |
| `NAVPANEL_TOKEN_TTL_HOURS` | `24` | 令牌有效期 |
| `NAVPANEL_PUBLIC_MODE` | 空 | 访客强制总开关 |
| `NAVPANEL_ALLOW_PRIVATE_ICONS` | `0` | 内网图标开关 |
| `NAVPANEL_TRUST_PROXY_HEADERS` | `0` | 反代转发头 |
| `NAVPANEL_TRUSTED_PROXY_IPS` | `127.0.0.1,::1` | 可信代理 |
| `NAVPANEL_WEB_DIR` | `/app/dist/html` | 镜像内产物目录 |
| `NAVPANEL_DATABASE_URL` | `sqlite:////app/data/navpanel.db` | 注意四个斜杠 |

Redis 三项默认**注释掉**，取消注释才会透传；启用前需在镜像里安装 `redis` 驱动（自定义镜像或构建参数）。

### 前端产物从哪来

| 方式 | 做法 | 适用 |
| --- | --- | --- |
| 镜像内置（默认） | 构建前 `npm run build:html`，镜像 `COPY dist/html` | 生产，产物随镜像版本走 |
| 宿主挂载覆盖 | `cp docker-compose.override.yml.example docker-compose.override.yml`，只读挂载 `./dist/html` | 改前端后只重启容器，不重建镜像 |

挂载会**遮盖**镜像内置的 `/app/dist/html`。宿主 `dist/html` 为空（没跑过构建）时页面白屏；删掉 override 文件并 `docker compose up -d` 可回到镜像产物。

覆盖文件里挂载的是宿主构建结果，镜像里的 `package.json` 仍用于版本号；两者不冲突。

### 镜像与发布

- 本地 `--build` 用 `local` 标签；
- 从仓库拉镜像时显式传 `NAVPANEL_IMAGE_TAG=<发布版本>`；
- 版本号也可通过 `NAVPANEL_VERSION` 显式注入，否则读镜像里的 `package.json`。

## 注意事项

- **不要直接 `cp navpanel.db` 备份**：WAL 模式还有 `.db-wal` / `.db-shm`，直接复制会漏掉未 checkpoint 的数据，必须走 `.backup()` 或打包整个卷
- **bind mount 先改属主**：`sudo chown -R 10001:10001 data`，否则以非 root 用户运行的容器无法建库
- **override 挂载是遮盖而非合并**：宿主目录为空时白屏，不是配置错误而是挂载覆盖了镜像产物

### 端口冲突

默认宿主端口 10000。改成 8000 后若报：

```text
failed to bind host port 0.0.0.0:8000/tcp: address already in use
```

先查占用者：

```bash
ss -lntp | grep ':8000'
systemctl status navpanel --no-pager   # 若是 install.sh 装的
docker ps -a --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

彻底改用 Docker 就停掉旧的：`systemctl stop navpanel && systemctl disable navpanel`；或者继续用 10000。

compose 上次失败会留下网络/卷/容器，重试前先 `docker compose down`（不加 `-v`，命名卷数据保留）。

Windows 上若报 `WinError 10013` 而不是 address already in use，通常是端口落在 Hyper-V/WSL 保留段；换到保留段外端口即可。

### 上线检查清单

- [ ] `dist/html` 已构建且与源码同步（`npm run build:html:check`）
- [ ] `.env` 里的口令/密钥不是示例值
- [ ] 数据卷已挂载，`docker compose ps` 显示 healthy
- [ ] 对外只暴露反代端口，不直接把容器端口开到公网
- [ ] 首次登录后改掉初始口令
- [ ] 已配置备份（页面手动或宿主 cron）
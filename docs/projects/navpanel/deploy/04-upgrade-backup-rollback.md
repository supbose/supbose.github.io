---
layout: DocLayout
sidebar: false
title: '升级、备份与回滚'
tagline: '先备份再升级后验证：.backup 一致性快照、三条升级路径、启动期幂等迁移与代码优先回滚'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 的升级原则是**先备份 → 再更新 → 重启验证 → 出问题回滚**。迁移没有独立命令，全部挂在服务启动流程里：`init_db()` 每次启动执行，自动建表、补列、建索引。

需要留档的是六类内容——数据库、签名密钥、背景图、图标缓存、导入导出目录、`.env`。其中数据库与密钥不可重建：`secret.key` 丢失只影响全员重新登录，数据库与 `backgrounds/` 丢失则无法还原。升级路径按部署方式分三种（发布包 `install.sh`、源码 `git pull`、Docker `--build`），Docker 细节见 [Docker 部署](/projects/navpanel/deploy/01-docker.html)。

## 核心特性

- **一致性备份** — 用 sqlite3 `.backup` 而非 `cp`：WAL 模式下未 checkpoint 的内容不会被漏掉，备份后可 `PRAGMA integrity_check` 期望返回 `ok`
- **无 CLI 也能备份** — Windows 或无 `sqlite3` 的环境用 Python 调同一个 `.backup()` 接口，Docker 在容器内执行
- **页面化备份** — 后台「数据库管理 → 立即备份」把快照写进 `backups/`，附同名 `.json` 元数据（来源方言、逐表行数、创建时间）
- **三条升级路径** — 发布 tar 包重跑 `install.sh`（失败自动回滚）、源码目录 `git pull` + 重建前端、Docker `up -d --build`
- **启动期幂等迁移** — `init_db()` 顺序为 `create_all()` → 迁移函数补列/改列/建索引 → 管理员账号不存在则创建；每条 `ADD COLUMN` 前先查列名
- **迁移只增不减** — 只做加列、补索引、扩列宽，旧代码读新库通常不会因多出的列报错
- **代码优先回滚** — 多数情况只需回滚代码；回滚数据库要停服务、覆盖主库、并删掉残留 `-wal` / `-shm`
- **回滚有安全副本** — 「回滚到此备份」先自动生成 `pre-restore-*`，再按 ORM 元数据重建表、分批导回并逐表核对行数
- **定时备份** — systemd timer 每天 `03:17` 左右、随机延迟 ≤5 分钟、`auto_backup.py --keep 14`，只清理 `snapshot`，`pre-restore` 永久保留
- **发布物可校验** — 发布目录带 `SHA256SUMS` 与 `VERSION`（含 `sha256`），上传后逐项核对

## 使用场景

- **常规版本升级**：备份 → 更新 → 重启验证 `version` 与结构，失败回退代码
- **故障止损**：新版跑不起来时只回滚代码；数据损坏才回滚库，且先确认安全副本可用
- **迁移旧数据**：从旧版本快照或旧导出文件迁入时，先核对列结构是否齐全
- **定期留档**：用 timer 或 cron 每日自动快照，异地同步前手工再打一份全库快照

## 快速上手

### 升级前备份

SQLite 一致性备份（**不要直接 `cp navpanel.db`**：WAL 模式下还有未 checkpoint 的内容，直接复制会得到不完整快照）：

```bash
STAMP=$(date +%F-%H%M)
mkdir -p backups
sqlite3 data/navpanel.db ".backup 'backups/navpanel-$STAMP.db'"
sqlite3 "backups/navpanel-$STAMP.db" "PRAGMA integrity_check;"   # 期望 ok
```

systemd 版（数据在 `/var/lib/navpanel`）：

```bash
STAMP=$(date +%F-%H%M)
sudo -u navpanel sqlite3 /var/lib/navpanel/navpanel.db \
  ".backup '/var/backups/navpanel-$STAMP.db'"
sudo -u navpanel sqlite3 "/var/backups/navpanel-$STAMP.db" "PRAGMA integrity_check;"
```

Windows / 无 sqlite3 CLI：

```powershell
python -c "import sqlite3; s=sqlite3.connect('data/navpanel.db'); d=sqlite3.connect('backups/navpanel.db'); s.backup(d); d.close(); s.close()"
```

Docker 用容器内 Python 调 `.backup()`，命令见 [Docker 部署](/projects/navpanel/deploy/01-docker.html) 的「备份与恢复」。保留最近 7 份，不要每次覆盖同一个文件。

页面方式：登录后台 →「数据库管理」→「立即备份」，快照落在 `backups/`，带同名 `.json` 元数据。

### 三种升级路径

一键安装 / 发布 tar 包（systemd）：**不要**执行 `git pull`——安装目录没有 `.git`，也没有 Node。正确做法是重新运行同版本 `install.sh`：

```bash
curl -fsSL <install.sh 地址> | tr -d '\r' | sudo bash
```

脚本会先快照代码、`.env` 与 systemd unit，升级失败自动回滚；前端产物随包携带，不需要现场构建。

源码部署（目录里有 `.git` 和 Node）：

```bash
cd /opt/navpanel
sudo -u navpanel git pull
sudo -u navpanel .venv/bin/pip install -q -r requirements.txt
sudo -u navpanel npm run build:html
sudo -u navpanel npm run build:html:check
sudo systemctl restart navpanel
```

本地开发：

```bash
pnpm start          # 停掉旧进程后重启
# 改过 frontend/ 先 npm run build:html
```

Docker：

```bash
docker compose up -d --build
# 只用宿主产物覆盖时：
# npm run build:html && docker compose restart navpanel
```

### 升级后验证

```bash
# 健康检查
curl -fsS http://127.0.0.1:8000/api/health
# Docker 默认端口 10000

# 版本号是否为新版本
curl -fsS http://127.0.0.1:8000/api/health | python -c 'import json,sys; print(json.load(sys.stdin)["version"])'

# 结构检查（登录后也可用数据库管理页「检查当前库」）
sqlite3 data/navpanel.db ".schema users"
sqlite3 data/navpanel.db ".schema items"
sqlite3 data/navpanel.db "PRAGMA index_list(items);"
```

再登录后台核对：

- 分组/卡片数据是否完整；
- 访客开关、站点标题、外观是否保留；
- 数据库管理页「检查当前库」返回 `ok: true`；
- 迁移日志：`journalctl -u navpanel -f` / `docker compose logs -f`。

### 回滚数据库

先判断回滚代码还是回滚库：多数情况**只需回滚代码，无需回滚库**——新版本只加列/补索引，旧代码读新库不会因为多出的列失败。顺序是回滚代码到上一个版本（`git checkout <tag>` / 重新运行旧版 `install.sh` / 旧镜像）→ 按上文验证 → 仍异常才考虑回滚数据库。

```bash
# 1) 停服务
sudo systemctl stop navpanel

# 2) 覆盖主库
sudo -u navpanel cp /var/backups/navpanel-YYYY-MM-DD-HHMM.db /var/lib/navpanel/navpanel.db

# 3) 删掉残留 WAL/SHM，避免和新库不匹配
sudo rm -f /var/lib/navpanel/navpanel.db-wal /var/lib/navpanel/navpanel.db-shm

# 4) 启动并验证
sudo systemctl start navpanel
curl -fsS http://127.0.0.1:8000/api/health
```

也可以用数据库管理页的「回滚到此备份」：它会先自动生成 `pre-restore-*` 安全副本，再按 ORM 元数据重建表、分批导回并逐表核对行数。回滚失败可用安全副本再回滚一次。

<Warning>回滚会覆盖所有账号配置与业务数据，确认后再执行。</Warning>

### 定时备份

systemd（安装脚本会装 `navpanel-backup.service` + `navpanel-backup.timer`）：

```bash
sudo systemctl enable --now navpanel-backup.timer
systemctl list-timers navpanel-backup.timer
sudo systemctl start navpanel-backup.service   # 手动跑一次
```

- 每天 `03:17` 左右，随机延迟 ≤5 分钟；
- `Persistent=true`，错过的班次开机补跑；
- `auto_backup.py --keep 14`，只清理 `snapshot`，`pre-restore` 永久保留。

cron：

```cron
17 3 * * * cd /opt/navpanel && sudo -u navpanel .venv/bin/python scripts/auto_backup.py --keep 14 >> /var/log/navpanel-backup.log 2>&1
```

Docker：宿主 cron 调 `docker compose exec` 或直接打包数据卷，见 [Docker 部署](/projects/navpanel/deploy/01-docker.html)。

## 配置

### 备份清单

| 内容 | 位置 | 是否可重建 |
| --- | --- | --- |
| 数据库 | `<数据目录>/navpanel.db`（WAL 还有 `-wal`/`-shm`） | 否 |
| 签名密钥 | `<数据目录>/secret.key` 或 `NAVPANEL_SECRET_KEY` | 否（丢失只影响登录） |
| 背景图 | `<数据目录>/backgrounds/` | 否（用户上传） |
| 图标缓存 | `<数据目录>/icons/` | 可按需重建 |
| 导入导出 | `<数据目录>/exports/`、`imports/` | 按需 |
| `.env` | 项目根 | 否（含口令与密钥） |

### 发布目录

```text
dist/publish/
├── install.sh
├── navpanel.tar.gz          # 固定名，顶层覆盖即升级
├── navpanel-<version>.tar.gz
├── SHA256SUMS
├── VERSION                  # version: x.y.z + sha256
└── archive/<version>/...
```

- 上传用二进制模式（`scp`/`rsync`/`sftp put`），避免 CRLF；
- 上传后核对：`curl -fsSL https://.../VERSION` 里的 `sha256` 与本地 `dist/publish/VERSION` 一致；
- 用户侧可用 `curl -fsSL .../SHA256SUMS -O && sha256sum -c --ignore-missing SHA256SUMS` 校验脚本与包。

## 注意事项

### 迁移如何执行

启动时 `init_db()` 的顺序：

1. `create_all()` 建新表；
2. 迁移函数补列/改列/建索引；
3. 管理员账号不存在时创建。

- 同步执行，数据量大时 `ALTER TABLE` 需要时间，**期间不要 kill 进程**；
- 幂等：每条 `ADD COLUMN` 前先查列名；
- 只做加列 / 补索引 / 扩列宽，旧代码读新库通常不会因多出的列报错；
- MySQL 的 DDL 隐式提交，中途失败时已加的列保留，下次启动补齐；
- 不改方言，SQLite / MySQL / PostgreSQL 共用一套逻辑。

### 旧备份 / 旧导出的兼容性

**升级前生成的快照不能直接导入或回滚到新版本**：导入/回滚会先校验列结构，旧快照缺 `groups.login_required` 等新列时会提示“缺少列”。两种处理：

1. 用同版本旧代码先恢复，再由新代码启动时自动补列；
2. 给快照补列后再操作：

```bash
sqlite3 backups/old.db "ALTER TABLE groups ADD COLUMN login_required BOOLEAN NOT NULL DEFAULT false;"
```

然后在数据库管理页点「检查」确认通过。升级后请重新做一份全库快照留档。

### 升级检查清单

- [ ] 已做一致性数据库备份（`.backup`，不是 `cp`）
- [ ] 已备份 `secret.key`、`backgrounds/`、`.env`
- [ ] 前端产物已构建并通过 `build:html:check`（源码/宿主覆盖场景）
- [ ] 升级后 `/api/health` 的 `version` 已变化
- [ ] 数据库管理页「检查当前库」通过
- [ ] 登录、访客视图、共享地址、图标抓取各抽验一次
- [ ] 出问题时有明确的代码回滚点与库备份
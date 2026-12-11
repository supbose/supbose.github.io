---
layout: DocLayout
sidebar: false
title: '数据库管理页'
tagline: '管理员专用 /database 页：库概况、任意方向转换、SQLite 导入、备份验证与回滚'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

数据库管理页地址是 `/database`，入口在后台总览的「数据库管理」卡片或侧栏。**仅管理员**可用：未登录跳回首页，非管理员看到无权限提示，所有接口都要求管理员令牌。

它是独立页面（`database.html` + `database.css` + `database.js`），不引用面板的样式与脚本，登录态复用面板令牌。

页面分四块：当前数据库、转换到目标库、导入数据、备份 / 验证 / 回滚，另有「已生成的 SQLite 文件」。所有执行类动作都要显式确认（`confirm`），覆盖已有数据时再叠一层 `overwrite`。

## 核心特性

- **当前库概况** — `GET /api/database` 返回当前库方言与逐表行数、支持的方言与驱动安装状态、导出目录 / 导入目录，以及已生成的导出文件与待导入文件列表
- **驱动状态前置提示** — SQLite 内置；MySQL 需 `pymysql`；PostgreSQL 需 `psycopg[binary]`。驱动未安装时页面直接提示，不会等到执行转换才报错
- **任意方向转换** — 把当前库的业务表复制到另一个库，支持 SQLite / MySQL / PostgreSQL 之间任意方向
- **只读检测** — `POST /api/database/preview` 只读查看两侧行数、目标库已有表、将要覆盖的内容，不写任何数据
- **执行需双确认** — `POST /api/database/transfer` 必须带 `confirm=true`；目标库已有同名表时先勾选「覆盖目标库中已存在的同名表」，请求还要 `overwrite=true`
- **迁移范围克制** — 只迁移本应用的业务表 `users` / `groups` / `items` / `icon_assets`（备份时还包括 `site_settings`）；目标库里的其他表不读取、不删除
- **路径约束** — SQLite 目标文件必须落在数据目录内（默认 `exports/`），文件名留空时自动生成 `exports/navpanel-时间.db`，防止任意路径写入
- **连接串切换** — 转换写入目标库，**当前进程仍连着原库**；要使新库生效，把目标连接串写入 `.env` 的 `NAVPANEL_DATABASE_URL` 后重启；勾选「自动更新数据库连接配置」时旧文件会备份为 `.env.bak`
- **结果逐表核对** — 转换成功后逐表核对行数并给出耗时，结果里的 `restart_required` 提示是否需要重启
- **导入到当前库** — 上传 `.db` / `.sqlite` / `.sqlite3` / `.db3`（`POST /api/database/import/upload`）或从已有待导入文件里选；「上传并检测」（`POST /api/database/import/preview`）只解析、不写库；「开始导入」（`POST /api/database/import`）必须带 `confirm=true`，勾选「允许覆盖当前库已有数据」时先删除当前库这些表再重建
- **导入规则** — 只处理 `users` / `groups` / `items` / `icon_assets` 四张表，文件里没有的表保持原样；上传文件落在数据目录的 `imports/`，只按裸文件名读取以挡路径穿越；导入前校验快照列结构，缺列会明确提示（例如旧版本快照缺 `groups.login_required`），不会默默写坏数据
- **全库快照** — `POST /api/database/backups` 把 ORM 元数据里的全部应用表存成快照：`users`、`groups`、`items`、`icon_assets`、`site_settings`，以及用户组、公开地址历史、审计日志、指标快照等
- **快照实现** — SQLite 用在线 backup API（WAL 模式下也一致）；MySQL / PostgreSQL 通过 SQLAlchemy 分批导出成 SQLite 文件
- **快照产物与列表** — 产物落在 `data/backups/`，旁边有同名 `.json` 元数据记录来源方言、逐表行数与创建时间；`GET /api/database/backups` 返回文件名、大小、修改时间、方言、类型（`snapshot` / `pre-restore`）、总行数
- **结构验证** — `GET /api/database/verify` 核对表、列、`ix_items_user_group_sort` 索引，SQLite 另跑 `integrity_check`，返回 `{ok, issues, tables}`；迁移或回滚后用它确认结构齐全
- **回滚带安全副本** — `POST /api/database/backups/restore`（body `{"name": "...", "confirm": true}`）：先自动生成一份 `pre-restore-*` 安全副本 → 按 ORM 元数据重建表、分批导回数据、逐表核对行数 → 回滚失败时可用安全副本再回滚一次
- **下载做了目录约束** — 快照走 `GET /api/database/backups/download?name=`，导出文件走 `GET /api/database/download?name=`；只接受对应目录内的裸文件名，路径穿越与伪装后缀会被拒绝
- **定时备份** — systemd 部署自带 `navpanel-backup.service` + `navpanel-backup.timer`

### 接口速查

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/api/database` | 概况、驱动状态、导出 / 导入文件列表 |
| POST | `/api/database/preview` | 只读检测目标库 |
| POST | `/api/database/transfer` | 执行转换（`confirm`，覆盖需 `overwrite`） |
| GET | `/api/database/download?name=` | 下载导出文件 |
| GET | `/api/database/backups` | 快照列表 |
| POST | `/api/database/backups` | 创建快照 |
| GET | `/api/database/backups/download?name=` | 下载快照 |
| GET | `/api/database/verify` | 检查结构 / 完整性 |
| POST | `/api/database/backups/restore` | 回滚（`confirm=true`） |
| POST | `/api/database/import/upload` | 上传待导入文件 |
| POST | `/api/database/import/preview` | 只读解析导入文件 |
| POST | `/api/database/import` | 执行导入（`confirm`，覆盖需 `overwrite`） |

## 使用场景

- **SQLite 起步后换库**：单机跑顺了要上多 worker，转 MySQL / PostgreSQL，转换期间原库仍可服务
- **迁移到新服务器**：目标写成 SQLite 文件或远端库，转换完把新库接上重启
- **从别处的 SQLite 文件并数据**：上传 `.db` 先只读检测结构与行数，确认后再导入当前库
- **升级或改库前留档**：先「立即备份」，把快照与 `.json` 元数据一起归档
- **升级 / 误操作后回滚**：从快照恢复，失败还能用自动生成的 `pre-restore-*` 副本再回滚一次
- **结构巡检**：迁移或回滚后跑一次 `verify`，确认表、列与 `ix_items_user_group_sort` 索引齐全

## 快速上手

### 进入页面

1. 用管理员账号登录面板，进后台 `/admin`，点总览的「数据库管理」卡片或侧栏同名入口
2. 首屏「当前数据库」核对方言、逐表行数与驱动状态
3. 先点「立即备份」生成一份快照，再做后续动作

### 备份与验证

```bash
BASE=http://127.0.0.1:8000        # 换成自己的部署地址
TOKEN=<管理员登录后拿到的 token>

curl -fsS -X POST "$BASE/api/database/backups" -H "Authorization: Bearer $TOKEN"
curl -fsS "$BASE/api/database/verify" -H "Authorization: Bearer $TOKEN"
```

### 转换到目标库

1. 选目标类型
2. 填参数：SQLite 只需文件名（留空自动生成 `exports/navpanel-时间.db`）；MySQL / PostgreSQL 填主机、端口、用户名、密码、数据库名，MySQL 还可指定字符集（默认 `utf8mb4`）
3. 点「检测目标库」只读查看两侧行数、目标库已有表与将要覆盖的内容
4. 目标库已有同名表时，勾选「覆盖目标库中已存在的同名表」
5. 点「开始转换」，请求带 `confirm=true`，覆盖时再加 `overwrite=true`
6. 按结果里的 `restart_required` 决定是否把 `NAVPANEL_DATABASE_URL` 写进 `.env` 并重启

### 定时备份（systemd 部署）

每天 `03:17` 左右由 `navpanel-backup.timer` 触发，`Persistent=true` 让错过的班次开机补跑，随机延迟 ≤5 分钟；实际执行 `python scripts/auto_backup.py --keep 14`，只清理 `kind=snapshot` 的旧快照。手工补跑：

```bash
sudo -u navpanel /opt/navpanel/.venv/bin/python /opt/navpanel/scripts/auto_backup.py --keep 14
```

### 更新与重启

页面里的「更新与重启」只给命令提示，**不会从 Web 触发停服或代码更新**。按部署方式手动执行：

```bash
# systemd / 一键安装：重新运行同版本 install.sh
sudo bash install.sh

# Docker
docker compose up -d --build
```

具体升级路径与回滚见[升级、备份与回滚](/projects/navpanel/deploy/04-upgrade-backup-rollback.html)。

## 配置

### 参数与规则

| 项 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `confirm` | `true` | 转换、导入、回滚的执行前置；缺省即拒绝 |
| `overwrite` | `true` | 目标库或当前库已有同名表、勾选覆盖时必需 |
| SQLite 目标文件名 | 留空 → `exports/navpanel-时间.db` | 必须落在数据目录内 |
| MySQL 字符集 | `utf8mb4` | 转换时可指定 |
| 迁移表 | `users` / `groups` / `items` / `icon_assets` | 备份额外包含 `site_settings` |
| 导出 / 导入 / 备份目录 | `exports/` / `imports/` / `data/backups/` | 只按裸文件名读取 |
| `NAVPANEL_DATABASE_URL` | 空（SQLite） | 切换库后写入 `.env` 并重启生效 |
| 自动备份保留 | `--keep 14` | 只清 `kind=snapshot`，`pre-restore` 永久保留 |
| 自动备份触发 | 每天 `03:17` 左右，随机延迟 ≤5 分钟 | systemd timer，`Persistent=true` |
| 数据库驱动 | SQLite 内置；MySQL `pymysql`；PostgreSQL `psycopg[binary]` | 未安装会在页面直接提示 |

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>转换成功了，但页面数据还是旧的？</h4>
    <p>转换只把业务表写进目标库，当前进程仍连着原库。把目标连接串写入 <code>.env</code> 的 <code>NAVPANEL_DATABASE_URL</code> 后重启；结果是 <code>restart_required</code> 就说明还在等这一步。勾选「自动更新数据库连接配置」时旧文件会备份为 <code>.env.bak</code>。</p>
  </div>
  <div class="faq-item">
    <h4>覆盖会连目标库里别的表一起删掉吗？</h4>
    <p>不会。只处理 <code>users</code> / <code>groups</code> / <code>items</code> / <code>icon_assets</code>（备份另含 <code>site_settings</code>），目标库的其他表不读取、不删除。但同名表的数据会被删除且不可恢复，导入时勾选「允许覆盖当前库已有数据」同理，执行前先手动备份一次。</p>
  </div>
  <div class="faq-item">
    <h4>大库转换能中途关页面或重启吗？</h4>
    <p>不能。转换耗时较长，执行期间不要关闭页面或重启服务；完成后会逐表核对行数并给出耗时，用它确认完整性。</p>
  </div>
  <div class="faq-item">
    <h4><code>pre-restore</code> 副本会被自动清理吗？</h4>
    <p>不会，<code>pre-restore-*</code> 永不自动删除；<code>auto_backup.py --keep 14</code> 只清理 <code>kind=snapshot</code> 的旧快照。回滚本身会覆盖所有账号配置与业务数据，页面有二次确认。</p>
  </div>
  <div class="faq-item">
    <h4>备份文件该怎么保管？</h4>
    <p>数据库里含口令哈希、公开地址与面板内容，快照应按敏感数据保管，不要放在公开目录。目标库参数不会回显到页面日志。</p>
  </div>
  <div class="faq-item">
    <h4>谁能进这个页面？</h4>
    <p>仅管理员：页面与全部接口都要求管理员令牌。SQLite 目标路径与下载文件名虽做了目录约束，仍建议只给管理员开放此页。</p>
  </div>
</div>
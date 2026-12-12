---
layout: DocLayout
sidebar: false
title: '数据模型'
tagline: 'NavPanel 库表结构：11 张表、幂等启动迁移与账号隔离级联'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / SQLAlchemy'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

数据库默认是 SQLite（`data/navpanel.db`），也可切到 MySQL / PostgreSQL。所有业务表都按 `user_id` 做账号隔离，公开视图与组员视图都在深拷贝上过滤。全库共 11 张表：面板数据 4 张（`users`、`user_slug_history`、`groups`、`items`），共享与配置 4 张（`user_groups`、`user_group_members`、`icon_assets`、`site_settings`），运维留痕 3 张（`audit_logs`、`metric_snapshots`、`schema_migrations`）。

表结构由 `app/db.py` 的 `init_db()` 维护：每次启动先 `create_all()` 建新表，再由迁移函数补列、改列、建索引，最后在管理员账号缺失时创建。迁移不区分方言，列名判定统一走 SQLAlchemy Inspector，不使用 SQLite 专有的 `PRAGMA table_info()`。

## 核心特性

- **账号隔离** — 所有业务表带 `user_id`，查询与写入都以 token 的 `user_id` 过滤，URL 只决定读哪份面板
- **11 张表** — 面板数据、共享与配置、运维留痕三类，`user_groups` 与 `user_group_members` 组成多对多共享关系
- **幂等启动迁移** — `init_db()` 每次启动执行，每条 `ADD COLUMN` 先查列名，重复启动不会重复添加
- **跨方言迁移** — 列存在性用 Inspector 判定，索引下发普通 `CREATE INDEX`（MySQL 不支持 `CREATE INDEX IF NOT EXISTS`），多 worker 撞车时复查已存在即视为成功
- **面板查询复合索引** — `ix_items_user_group_sort (user_id, group_id, sort)`，匹配面板固定的「账号 + 分组 + 排序」模式
- **级联删除** — 删账号连带分组、卡片、成员关系、指标快照；删分组连带组内卡片
- **只追加审计** — `audit_logs` 不更新不删除，恢复/导入后再另起会话写入，避免被回滚
- **按天快照** — `metric_snapshots` 只在读取总览时 upsert，不记录 IP 等个人信息

## 实体关系

```text
users 1 ── n groups 1 ── n items
  │                  └─ items.group_id 可为 NULL（未分组卡片）
  ├─ 1 ── n user_slug_history       # 旧公开地址（永久占用，302 用）
  ├─ 1 ── n user_groups（作为宿主）
  ├─ n ── n user_groups（作为成员，经 user_group_members）
  ├─ 1 ── n metric_snapshots        # 每日指标快照
  └─ 1 ── n audit_logs（user_id 可为 NULL，记录用户名与 IP）

icon_assets                         # 图标库元数据，文件在 data/icons/
site_settings（单行 id=1）          # 站点标题/页脚/主题/访客总开关
schema_migrations                   # 已执行的一次性数据迁移
```

删除账号会级联删除其分组、卡片、成员关系与指标快照；删除分组会级联删除组内卡片。

## 表结构

#### users

| 列 | 类型 | 说明 |
| --- | --- | --- |
| `id` | int PK | 主键 |
| `username` | varchar(64) unique | 登录名，只允许字母/数字/`_`/`-` |
| `public_slug` | varchar(32) unique, null | 公开地址，与登录名解耦；NULL 表示待回填 |
| `password_hash` | varchar(255) | PBKDF2-HMAC-SHA256（26 万轮 + 随机盐） |
| `is_admin` | bool | 管理员 |
| `token_version` | int default 0 | 改密/禁用时自增，旧令牌立即失效 |
| `is_active` | bool default true | 禁用后不能登录，现有令牌失效 |
| `allow_guest` | bool default true | 是否允许访客看自己的面板 |
| `show_search` | bool default true | 是否显示搜索框 |
| `hide_topbar` | bool default false | 是否隐藏顶栏 |
| `card_popup_style` | varchar(16) default `modal` | `modal` / `drawer` |
| `card_layout` | varchar(16) default `center` | `center` / `horizontal` / `text` / `split` |
| `card_columns` | int default 0 | 0=自动，2–6 固定列数 |
| `background_image` | varchar(500) default `''` | 本地 `/backgrounds/...` 或 http(s) 外链 |
| `background_opacity` | int default 100 | 0–100 |
| `background_enabled` | bool default true | 是否渲染背景 |
| `strict_public_url` | bool default false | 访客地址是否 DNS 严格校验 |
| `created_at` | datetime | UTC |

#### user_slug_history

| 列 | 说明 |
| --- | --- |
| `slug` unique | 历史公开地址 |
| `user_id` | 外键，级联删除 |
| `orphaned` | 账号删除后置 true，永久占用但不再跳转 |

#### groups

| 列 | 说明 |
| --- | --- |
| `user_id` | 外键，级联删除 |
| `title` | varchar(120)；接口限制 1–60 |
| `sort` | 组内顺序 |
| `login_required` | 仅登录后显示；访客视图整组过滤 |
| `created_at` | UTC |

#### items

| 列 | 说明 |
| --- | --- |
| `user_id` / `group_id` | 外键；`group_id` 可空（未分组） |
| `title` | varchar(120)；接口限制 ≤60 |
| `url` / `lan_url` | Text；接口限制 ≤2048 |
| `description` | varchar(255)；接口限制 ≤200 |
| `icon` | varchar(255) |
| `open_method` | varchar(16)：`new` / `self` / `iframe` |
| `icon_bordered` | 图标描边 |
| `login_required` | 仅登录可见；访客视图整条过滤 |
| `pinned` | 组内置顶 |
| `tags` | varchar(255)，逗号分隔；接口限制 ≤500、最多 10 个 |
| `visit_count` | int，服务端原子自增 |
| `sort` | 组内顺序 |
| `created_at` | UTC |

复合索引 `ix_items_user_group_sort (user_id, group_id, sort)`：面板固定按「账号 + 分组 + 排序」查询，避免全表扫描后再排序。

#### icon_assets

| 列 | 说明 |
| --- | --- |
| `filename` unique | 图标文件名（内容哈希） |
| `name` / `category` | 展示名与分类（`自动抓取` / `自定义`） |
| `created_at` | UTC |

图标文件本身在 `data/icons/`，这张表只存元数据；启动时会自动收录目录里未登记的历史文件。

#### user_groups

| 列 | 说明 |
| --- | --- |
| `name` unique（≤60） | 组名，重名 409 |
| `owner_id` | 宿主账号，级联删除 |
| `allow_lan` / `allow_private` | 浏览权，默认 true |

#### user_group_members

| 列 | 说明 |
| --- | --- |
| `group_id` + `user_id` unique | 成员关系；一人可加入多组 |

#### site_settings

固定单行 `id=1`：

| 列 | 说明 |
| --- | --- |
| `site_title` | varchar(64)，空串不显示 |
| `footer_text` | varchar(500)，支持 `{year}` 与白名单 HTML |
| `theme_tokens` | Text，JSON `{"dark":{},"light":{}}`，空串=默认样式 |
| `default_theme` | `dark` / `light`（`auto` 是前端选择，解析后落在两套之一） |
| `public_mode` | 访客总开关，默认 false |
| `updated_at` | UTC |

#### audit_logs

| 列 | 说明 |
| --- | --- |
| `created_at` | 索引，UTC |
| `user_id` / `username` | 操作人；恢复类操作可能为 NULL/空 |
| `action` | varchar(64)，索引 |
| `ip` | varchar(64) |
| `detail` | Text（≤500 字符） |

只追加。恢复/导入会重建业务表，这类操作的审计在恢复完成后另起会话写入，避免被回滚。

#### metric_snapshots

| 列 | 说明 |
| --- | --- |
| `user_id` + `day` unique | `day` 为 UTC 自然日 `YYYY-MM-DD` |
| `items_total` / `groups_total` / `visits_total` | 当日值 |
| `sessions_active` | 可空；无 Redis 时无法精确统计 |
| `recorded` | 标记哪些列由事件埋点写入；NULL 表示旧版全量快照 |

只在读取总览时按天 upsert；不记录 IP 等个人信息。旧库无历史快照时，数量指标按 `created_at` 估算，访问量与会话数返回 `null`，前端显示「暂无数据」而不是编造 0%。

#### schema_migrations

| 列 | 说明 |
| --- | --- |
| `name` PK | 迁移名，即版本 |
| `applied_at` | 执行时间 |

记录已执行的一次性数据迁移，重复启动不会重放。

## 启动迁移

每次启动都会执行 `app/db.py` 的 `init_db()`，顺序固定：

1. `create_all()` 建新表
2. 迁移函数补列、改列、建索引
3. 管理员账号不存在时创建

迁移不区分方言：列名判定统一走 SQLAlchemy Inspector，不使用 SQLite 专有的 `PRAGMA table_info()`。

#### 会自动补齐的列

| 表 | 列 | 默认值 | 用途 |
| --- | --- | --- | --- |
| `users` | `token_version` | 0 | 改密吊销旧令牌 |
| `users` | `allow_guest` | true | 访客查看开关 |
| `users` | `show_search` | true | 搜索框 |
| `users` | `strict_public_url` | false | 严格地址校验 |
| `users` | `hide_topbar` | false | 隐藏顶栏 |
| `users` | `card_popup_style` | `modal` | 弹窗形态 |
| `users` | `card_layout` | `center` | 卡片布局 |
| `users` | `card_columns` | 0 | 每行列数 |
| `users` | `background_image` | `''` | 背景图 |
| `users` | `background_opacity` | 100 | 不透明度 |
| `users` | `background_enabled` | true | 背景开关 |
| `items` | `login_required` | false | 卡片仅登录可见 |
| `items` | `icon_bordered` | false | 图标描边 |
| `groups` | `login_required` | false | 分组仅登录显示 |
| `site_settings` | `theme_tokens` | `''` | 外观令牌 |
| `site_settings` | `default_theme` | `dark` | 默认主题 |
| `site_settings` | `public_mode` | false | 访客总开关 |
| `items` | 索引 `ix_items_user_group_sort` | `(user_id, group_id, sort)` | 列表查询 |

另有两条「改数据/改列宽」而不是加列：

- `site_settings.site_title` 的值恰好等于历史默认 `NavPanel` 时清空；自定义过的不动
- MySQL/PostgreSQL 上 `site_settings.footer_text` 从 `VARCHAR(200)` 扩到 `VARCHAR(500)`；SQLite 不校验 VARCHAR 长度，无需改表

#### 幂等与失败恢复

- 每条 `ADD COLUMN` 前先查列名，重复启动不会重复添加
- MySQL 的 DDL 隐式提交，迁移中途失败时已加的列保留，下次启动自动补齐剩余列
- 索引不用 MySQL 不支持的 `CREATE INDEX IF NOT EXISTS`，而是 Inspector 判定后下发普通 `CREATE INDEX`；多 worker 并发启动撞车时，复查确认已存在即视为成功

#### 升级兼容

本版本只做加列 / 补索引 / 扩列宽，旧代码读新库不会因多出的列报错，所以多数情况只需回滚代码、无需回滚库。

但旧备份 / 旧导出文件不能直接导入或回滚到新版本：导入/回滚会先校验快照列结构，升级前生成的快照缺 `groups.login_required` 等列，会提示缺少列。处理方式：

1. 用同版本旧代码先恢复，再由新代码启动时自动补列
2. 或给快照补列后再操作：

```bash
sqlite3 backups/old.db "ALTER TABLE groups ADD COLUMN login_required BOOLEAN NOT NULL DEFAULT false;"
```

然后用数据库管理页的「检查」确认通过。升级后请重新做一份全库快照留档。

#### 方言差异

| 项 | SQLite | MySQL | PostgreSQL |
| --- | --- | --- | --- |
| 锁粒度 | 库级写锁 | 行级 | 行级 |
| 并发写 | 不适合大量并发 | 适合 | 适合 |
| 迁移改列宽 | 无需（VARCHAR 不校验） | `MODIFY COLUMN` | `ALTER COLUMN ... TYPE` + `SET DEFAULT` 两条 |
| 备份实现 | 在线 backup API | SQLAlchemy 分批导出成 SQLite | 同 MySQL |

切换数据库后需要重新登录（令牌仍有效，但数据在新库）；原库不会自动迁移，请用数据库管理页转换或备份恢复，见 [数据库管理页](/projects/navpanel/guide/09-database-console.html)。

## 账号隔离与级联

- 所有查询都带 `user_id` 条件；写接口只按 token 的 `user_id` 过滤，URL 只决定「读哪份面板」
- 公开/组员视图在深拷贝上过滤，不修改宿主数据，也不污染缓存
- 删除账号：分组、卡片、成员关系、指标快照级联删除；slug 进历史表并标记 orphaned
- 删除分组：组内卡片级联删除
- 删除图标资源：卡片引用回退首字母，不删卡片

## 注意事项

- **图标与背景不在库里**：`icon_assets` 只存元数据，文件在 `data/icons/`，备份要单独拷贝目录
- **一次性迁移不会重放**：执行过的数据迁移记在 `schema_migrations`，重复启动只补齐缺的列，不重跑旧的
- **`group_id` 可空**：卡片可以不属于任何分组，面板把它们单独渲染
- **审计日志只追加**：恢复/导入类操作的记录在恢复完成后才写入，不能靠它追溯被回滚的旧数据
- **`default_theme` 只有 `dark`/`light`**：`auto` 是前端的跟随系统选项，解析结果落在两套主题之一
- **旧快照要先补列**：升级前的备份缺 `groups.login_required` 等列，直接恢复会被拒绝，需旧代码恢复或手工 `ALTER TABLE`
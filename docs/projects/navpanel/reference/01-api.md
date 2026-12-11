---
layout: DocLayout
sidebar: false
title: '接口参考'
tagline: 'NavPanel 全部 HTTP 接口清单：13 个模块的方法、路径、鉴权与状态码'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / SQLAlchemy'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 的 HTTP 接口全部挂在 `/api` 下，除登录与公开接口外都需要 `Authorization: Bearer <token>`。应用不提供 `/docs`、`/redoc` 与 `/openapi.json`，本页就是接口清单。页面路由（`/`、`/admin`、`/database`、`/preview`、`/u/{slug}`）不出现在 `/api` 前缀里，由同一进程直接托管。

接口按模块分成 13 节：认证、首屏、分组、卡片、书签、配置、图标、设置、用户、用户组、审计、数据库、指标。每节一张表，列出方法、路径、鉴权与用途；字段长度、枚举值与返回结构写在表后。请求体格式、时间字段口径、错误结构与状态码统一放在「认证与约定」。

## 核心特性

- **单一前缀** — 全部业务接口在 `/api` 下，页面路由与根路径静态资源由同一进程托管，无需第二个服务
- **Bearer 鉴权** — 除 `POST /api/auth/login`、`/api/public/*`、`/api/health`、`GET /api/site` 等公开接口外，均校验 Bearer token
- **部分更新语义** — PATCH 类接口只改传上来的字段，未传字段保持不变；`PATCH /api/items/{id}` 改 `group_id` 即跨组移动
- **统一错误结构** — 失败一律返回 `{"detail": "..."}`，配合 `400`/`401`/`403`/`404`/`409`/`413`/`422`/`429` 区分原因
- **枚举防护与限流** — 面板接口统一用 `404` 掩盖资源是否存在；登录与图标抓取超限返回 `429`
- **无 OpenAPI 入口** — `/docs`、`/redoc`、`/openapi.json` 全部关闭，`/api/metrics` 也不进 schema，接口口径以本页表格为准

## 接口总览

不属于 `/api` 的页面路由由应用进程直接托管，与 API 共用同一端口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 面板页；注入资源版本号、站点标题、主题；支持 ETag/304 |
| GET | `/admin` | 后台管理页（未登录由前端跳回面板） |
| GET | `/database` | 数据库管理页 |
| GET | `/preview` | 外观预览页（配合预览令牌） |
| GET | `/u/{slug}` | 用户专用地址；旧 slug 命中历史表时 302 |
| GET | `/favicon.ico` | 站点图标；产物缺失回退 204 |
| GET | `/{静态文件}` | `theme-init.js`、`style.css`、`app.js`、`favicon.ico` 等根路径资源 |

## 认证与约定

请求与响应体统一为 JSON，上传类接口用 `multipart/form-data`。

- 时间字段为 ISO 8601，数据库里存 UTC
- 列表接口默认按排序字段返回
- 更新类接口只传要改的字段，未传字段保持不变
- 错误响应统一为 `{"detail": "..."}`

| 状态码 | 含义 |
| --- | --- |
| `400` | 参数不合法（地址、slug、分组归属等） |
| `401` | 未登录、令牌过期/被吊销 |
| `403` | 已登录但权限不足（仅管理员接口） |
| `404` | 资源不存在；面板接口统一用它防枚举 |
| `409` | 唯一性冲突（用户名、slug、组名） |
| `413` | 上传文件超过限制 |
| `422` | 请求体校验失败（字段长度、枚举值等） |
| `429` | 登录/图标抓取被限流 |

## 认证

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/auth/login` | 公开 | `{username, password}` → `{token, user}` |
| POST | `/api/auth/logout` | 登录 | 204；Redis 启用时立即吊销当前 `jti` |
| GET | `/api/auth/me` | 登录 | 当前用户 |
| POST | `/api/auth/preview-token` | 登录 | 签发 1 小时只读预览令牌 |
| GET | `/api/auth/sessions` | 登录 | 当前会话 `jti`/过期时间/令牌版本/活跃数 |
| POST | `/api/auth/sessions/revoke-all` | 登录 | 204；令牌版本自增，全部设备失效 |
| POST | `/api/auth/password` | 登录 | `{old_password, new_password}`，204 |

`/api/auth/me` 返回的 `user` 字段与 `bootstrap` 中的一致，包含 id、用户名、公开地址、是否管理员等。

## 首屏

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/bootstrap` | 登录 | `{user, groups, items}` 一次拿到登录态首屏 |
| GET | `/api/panels/{slug}` | 可选登录 | 专用地址：`owner` / `readonly`，统一 404 |
| GET | `/api/public/meta` | 公开 | `{allowed, username, public_mode, show_search}` |
| GET | `/api/public/panel` | 公开 | 默认面板脱敏数据；访客关闭时 404 |
| GET | `/api/overview/stats` | 登录 | 总览指标与昨日/上周环比 |
| GET | `/api/health` | 公开 | `{status, version, public_mode, database, redis}` |

`/api/panels/{slug}` 的返回结构：

```json
{
  "mode": "owner",
  "user": {"id": 1, "username": "admin", "public_slug": "u-1a2b3c4d", "is_admin": true},
  "groups": [...],
  "items": [...],
  "owner": {"id": 1, "public_slug": "u-1a2b3c4d", "username": "admin"},
  "public_filtered": false,
  "show_search": true,
  "hide_topbar": false,
  "card_layout": "center",
  "card_columns": 0,
  "background_image": "",
  "background_opacity": 100,
  "background_enabled": true
}
```

- `owner` 模式带 `user` 与完整数据
- `readonly` 模式按组权限过滤，不返回宿主的 `user` 身份字段
- 匿名只读时 `public_filtered=true`，内网地址与私密内容已剔除

## 分组

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/groups` | 登录 | 当前账号分组列表 |
| POST | `/api/groups` | 登录 | `{title, login_required}`，201 |
| PATCH | `/api/groups/{id}` | 登录 | `{title?, login_required?}` |
| DELETE | `/api/groups/{id}` | 登录 | 204；级联删除组内卡片 |
| POST | `/api/groups/reorder` | 登录 | `{ids:[...]}`，204 |

`title` 1–60 字；`login_required` 为「仅登录后显示」。

## 卡片

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/items` | 登录 | 可 `?group_id=` 过滤 |
| POST | `/api/items` | 登录 | 新建，201 |
| PATCH | `/api/items/{id}` | 登录 | 改字段；`group_id` 变动即跨组移动 |
| DELETE | `/api/items/{id}` | 登录 | 204 |
| POST | `/api/items/{id}/visit` | 登录 | 204；原子自增访问次数 |
| POST | `/api/items/reorder` | 登录 | `{ids:[...]}`，最多 500，204 |

创建/更新字段：

| 字段 | 类型 | 限制 |
| --- | --- | --- |
| `title` | string | 1–60，必填 |
| `url` | string | 1–2048，必填 |
| `lan_url` | string | ≤2048，可选 |
| `description` | string | ≤200 |
| `icon` | string | ≤255 |
| `open_method` | string | `new` / `self` / `iframe`，默认 `new` |
| `group_id` | int/null | 可选；不归属任何组时为 null |
| `login_required` | bool | 默认 false |
| `icon_bordered` | bool | 默认 false |
| `pinned` | bool | 默认 false |
| `tags` | string | ≤500，逗号分隔，最多 10 个 |
| `sort` | int | 由服务端维护，不直接写 |

响应额外包含 `visit_count`。

## 书签

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/bookmarks/preview` | 登录 | multipart `file`；只读解析 |
| POST | `/api/bookmarks/import` | 登录 | multipart `file` + 可选 `group_id` |
| GET | `/api/bookmarks/export?format=html\|opml\|json` | 登录 | 下载文件 |

预览返回 `{format, group_count, item_count, total, skipped, group_names}`；导入返回 `{format, created_groups, created_items, duplicates, skipped, group_names}`。

## 配置

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/config/preview` | 登录 | multipart `file`；校验 format/version |
| POST | `/api/config/import` | 登录 | 合并导入 |
| GET | `/api/config/export` | 登录 | 下载 `navpanel-config-*.json` |

格式标识 `format="navpanel-config"`，当前 `version=1`；不匹配会返回 400 并说明原因。

## 图标

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/icons/fetch` | 登录 | `{url}` → 最多 6 个候选图标 |
| POST | `/api/icons/auto-fill` | 登录 | `{limit?:1-50, failed_ids?:[]}` 批量补全 |
| GET | `/api/icons/library` | 登录 | 图标库列表 |
| POST | `/api/icons/library` | 登录 | multipart `file` + 可选 `name`/`category` |
| DELETE | `/api/icons/library/{id}` | 管理员 | 204；删除文件并让引用回退首字母 |
| POST | `/api/icons/library/delete` | 管理员 | `{ids:[...]}`，最多 200 |

抓取受 IP 限流（Redis 启用时），超限返回 429。

## 设置

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/settings` | 登录 | 账号设置 |
| PATCH | `/api/settings` | 登录 | 只传要改的字段 |
| POST | `/api/settings/background` | 登录 | multipart `file`，≤8MB |
| GET | `/api/settings/backgrounds` | 管理员 | 背景库列表（含 `used_by`） |
| DELETE | `/api/settings/backgrounds/{name}` | 管理员 | 删除文件并清空引用 |
| GET | `/api/site` | 公开 | 站点标题、页脚、主题、访客开关 |
| PATCH | `/api/site` | 管理员 | 改站点设置 |

账号设置字段：

```json
{
  "allow_guest": true,
  "show_search": true,
  "hide_topbar": false,
  "card_popup_style": "modal",
  "card_layout": "center",
  "card_columns": 0,
  "background_image": "",
  "background_opacity": 100,
  "background_enabled": true,
  "strict_public_url": false,
  "public_slug": "u-1a2b3c4d",
  "public_mode": false
}
```

`PATCH /api/settings` 可额外传 `slug` 修改公开地址；冲突返回 409。

站点设置字段：`title`（≤64）、`footer`（≤500，白名单 HTML）、`public_mode`、`default_theme`（`dark`/`light`/`auto`）、`theme_tokens`（`{dark:{}, light:{}}`）。

## 用户

全部接口需管理员身份。

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/users` | 管理员 | 全部账号：id、用户名、公开地址、管理员/启用状态、归属组、创建时间 |
| POST | `/api/users` | 管理员 | `{username, password, is_admin, slug?}`，201 |
| PATCH | `/api/users/{id}` | 管理员 | `{is_active?, is_admin?, slug?}` |
| POST | `/api/users/{id}/password` | 管理员 | `{password}`，204 |
| DELETE | `/api/users/{id}` | 管理员 | 204；级联删除面板数据 |

限制：不能禁用/降级自己；超级管理员（id 最小管理员）不可删除、禁用、降级。

## 用户组

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/user-groups` | 管理员 | 全部用户组 |
| POST | `/api/user-groups` | 管理员 | `{name, owner_id, member_ids[], allow_lan?, allow_private?}`，201 |
| PATCH | `/api/user-groups/{id}` | 管理员 | 改名/换宿主/替换成员/调权限 |
| DELETE | `/api/user-groups/{id}` | 管理员 | 204 |
| GET | `/api/user-groups/mine` | 登录 | 当前用户所在的组，含共享地址与权限 |

`allow_lan`、`allow_private` 默认 `true`；同名组返回 409；宿主不能同时是成员。

## 审计

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/audit?action=&limit=&offset=` | 管理员 | 分页查询，返回 `{total, entries}` |

`limit` 默认 20；`action` 为空返回全部；条目包含 `created_at`、`username`、`action`、`ip`、`detail`。

## 数据库

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/database` | 管理员 | 概况、驱动状态、导出/导入文件 |
| POST | `/api/database/preview` | 管理员 | 只读检测目标库 |
| POST | `/api/database/transfer` | 管理员 | 转换；`confirm=true`，覆盖需 `overwrite=true` |
| GET | `/api/database/download?name=` | 管理员 | 下载导出文件 |
| GET | `/api/database/backups` | 管理员 | 快照列表 |
| POST | `/api/database/backups` | 管理员 | 创建快照，201 |
| GET | `/api/database/backups/download?name=` | 管理员 | 下载快照 |
| GET | `/api/database/verify` | 管理员 | 结构/完整性检查 |
| POST | `/api/database/backups/restore` | 管理员 | `{name, confirm:true}` 回滚 |
| POST | `/api/database/import/upload` | 管理员 | 上传待导入 SQLite |
| POST | `/api/database/import/preview` | 管理员 | 只读解析 |
| POST | `/api/database/import` | 管理员 | 执行导入；`confirm`，覆盖需 `overwrite` |

## 指标

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/metrics` | 管理员 JWT 或静态 token | Prometheus 文本；不在 OpenAPI schema 中 |

配置 `NAVPANEL_METRICS_TOKEN` 后，Prometheus 用 `Authorization: Bearer <该值>` 抓取；否则接受管理员 JWT（24 小时过期，不适合长期抓取）。

指标清单与 PromQL 示例见 [限制与错误](/projects/navpanel/reference/06-limits-and-errors.html) 与 [安全设计](/projects/navpanel/reference/05-security.html) 的可观测性部分，或直接参考 `app/metrics.py`、`app/api/metrics.py`。

## 调用示例

```bash
BASE=http://127.0.0.1:8000

# 登录
TOKEN=$(curl -fsS -X POST $BASE/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"你的口令"}' | python -c 'import json,sys; print(json.load(sys.stdin)["token"])')

# 首屏
curl -fsS $BASE/api/bootstrap -H "Authorization: Bearer $TOKEN"

# 新建分组
curl -fsS -X POST $BASE/api/groups \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"title":"常用","login_required":false}'

# 新建卡片
curl -fsS -X POST $BASE/api/items \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"title":"GitHub","url":"https://github.com","group_id":1,"open_method":"new"}'

# 导出配置
curl -fsS "$BASE/api/config/export" -H "Authorization: Bearer $TOKEN" -o navpanel-config.json
```

## 注意事项

- **没有 OpenAPI 文档可查**：`/docs`、`/redoc`、`/openapi.json` 关闭，路径与字段以本页表格为准
- **面板接口的 404 是刻意的**：无权限与不存在统一返回 `404`，用于防枚举，不要把它当故障排查
- **PATCH 只改传上来的字段**：想清空某字段要显式传值，不能靠省略
- **图标抓取限流依赖 Redis**：未启用 Redis 时 `NAVPANEL_ICON_FETCH_LIMIT` 不生效，超限 `429` 不会出现
- **`/api/metrics` 两种凭据**：设 `NAVPANEL_METRICS_TOKEN` 用静态 token 抓取；不设则用管理员 JWT，24 小时后失效
- **配置导入有格式版本**：要求 `format="navpanel-config"` 且 `version=1`，否则返回 400 并说明原因
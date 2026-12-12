---
layout: DocLayout
sidebar: false
title: 'HTTP 接口参考'
tagline: '全部接口：逐模块方法/路径/参数/响应、SSE 事件、状态码、请求链路与排障'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
stack: 'Python 3.11+ / Flask / SSE'
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇是后端服务（musicdl-server）对外 HTTP API 的完整参考。服务默认监听 `127.0.0.1:52341`，**无认证**；前端、Tauri 壳与本机程序都可直接调用。接口实现在 `src-modular/qsm_server/routes/`（12 个蓝图），领域逻辑在其下的领域层；运行与部署见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)。

接口可分为三类：普通 JSON 接口（健康、源、历史、配置、缓存统计等）、**SSE 流式接口**（搜索、下载、测速，进度以事件推送）、文件下发接口（播放缓存、本地文件、转码产物，支持 Range）。所有业务接口都在 `/api` 前缀下，没有第二进程，也没有 OpenAPI 文档可查——**本页即接口契约**。

读法：先看「认证与约定」了解通用口径与状态码，再按需查各模块表格；调用链路上遇到问题时跳「请求链路」与「故障排查」。

## 核心特性

- **单一前缀、无认证** — 全部接口在 `/api` 下，靠 Host/Origin 白名单与仅回环绑定防护，不设 token；不要把端口暴露到局域网
- **SSE 流式进度** — 搜索/下载/测速用 `data: <JSON>` 逐批推送，`data: [DONE]` 或流结束标记收尾；单源失败不影响其他源
- **即点即放** — `/api/cache-file` 支持 Range（206）与 `.part` 双向回退，下载未完成时也能拖进度条听后半段
- **白名单路径** — 本地文件读取/删除走同一套 `resolve + relative_to` 目录白名单，防目录穿越
- **契约版本可协商** — `api_version=2` 经 `/api/health` 下发，客户端断言同值；`version`/`musicdl_version` 仅供展示排查
- **部分更新配置** — `POST /api/settings` 只改传上来的字段，目标目录保存前会实际写探测文件验证可写

## 认证与约定

请求体统一为 JSON（`Content-Type: application/json`），文件下发类接口用 GET/DELETE + 查询参数。

| 约定 | 说明 |
| --- | --- |
| 地址 | 默认 `127.0.0.1:52341`；`BACKEND_PORT` 覆盖（优先级高于 `conn.SERVER_PORT`） |
| 认证 | 无 token / 无 API key；安全依赖仅回环绑定 + Host/Origin 白名单 |
| Host 校验 | 拒绝非本机 Host 头，防 DNS rebinding（恶意域名解析到 127.0.0.1） |
| Origin 校验 | 带 `Origin` 且不在白名单 → 403；桌面原生客户端不发 Origin，不受影响 |
| 请求体 | JSON；解析失败返回 400 `{"error": "..."}` |
| SSE 响应 | `text/event-stream`；参数校验失败仍走普通 JSON 400，运行期错误走流内 `{"type":"error"}` |
| 契约版本 | `api_version=2`，仅接口结构不兼容才 +1 |

### 状态码

| 状态码 | 含义 | 常见接口 |
| --- | --- | --- |
| `200` | 成功 | 绝大多数 JSON 接口 |
| `206` | Partial Content，Range 命中 | `/api/cache-file`、`/api/local-file` |
| `400` | 参数缺失/不合法 | `keyword` 为空、`quality` 非法、缓存文件名非法、JSON 解析失败 |
| `403` | 路径越界 / Origin 不在白名单 | `/api/local-file` 路径不在白名单、跨站请求 |
| `404` | 资源不存在 | 缓存文件已被剪切走、历史记录不存在、本地文件被移动 |
| `409` | 文件被占用 | 删除正在转码/播放的本地文件 |
| `500` | 服务端故障 | 缓存目录读取失败、数据库查询失败、删除失败 |

错误响应统一为 `{"error": "..."}`，SSE 流内错误为 `{"type":"error","error":"..."}` 或 `{"type":"source_error",...}`。

## 接口总览

按模块分组。SSE 接口标记「流式」，文件接口标记「文件」。

| 分组 | 接口 | 类别 | 说明 |
| --- | --- | --- | --- |
| 健康与源 | `GET /api/health` | JSON | 探活 / 版本协商 |
| | `GET /api/sources` | JSON | 全部源 + 国内/海外分区 + 自定义源 |
| 搜索 | `POST /api/search` | SSE | 多源并发搜索 |
| | `POST /api/search/suggest` | JSON | 搜索联想词 |
| | `POST /api/parse_playlist` | JSON | 解析歌单分享链接 |
| 下载 | `POST /api/download` | SSE | 批量下载 + 完成后搬运 |
| 测速 | `POST /api/speedtest` | SSE | 手动测速 |
| | `GET /api/speedtest/summary` | JSON | 最近一轮结果与状态 |
| 缓存 | `GET /api/cache-file` | 文件 | 播放缓存下发（Range + `.part` 回退） |
| | `GET/DELETE /api/local-file` | 文件/JSON | 已下载文件直读 / 删除 |
| | `GET /api/cache-stat` | JSON | 缓存统计 |
| | `POST /api/cache-clean` | JSON | 清空缓存 |
| | `POST /api/cache-release` | JSON | 定向释放冗余缓存 |
| 历史 | `GET /api/history` | JSON | 分页查询 |
| | `DELETE /api/history` | JSON | 清空记录 |
| | `DELETE /api/history/<id>` | JSON | 删除单条 |
| 转码 | `GET /api/transcode/tasks` | JSON | 任务列表 |
| | `POST /api/transcode` | JSON | 提交任务 |
| | `DELETE /api/transcode/tasks/<id>` | JSON | 删除任务 |
| | `POST /api/transcode/tasks/<id>/retry` | JSON | 重试 |
| | `POST /api/transcode/tasks/cancel-all` | JSON | 取消全部 |
| | `DELETE /api/transcode/output/<id>` | JSON | 删除产物 |
| | `GET /api/transcode/thumbnail` | 文件 | 缩略图 |
| | `POST /api/transcode/files` | JSON | 文件列表 |
| | `POST /api/transcode/files/register` | JSON | 注册文件 |
| | `POST /api/transcode/meta` | JSON | 元数据 |
| 配置 | `GET/POST /api/settings` | JSON | 读取 / 部分更新配置 |
| 自定义音源 | `GET/POST/DELETE /api/custom-sources` | JSON | 列表 / 导入 / 删除 |
| | `POST /api/custom-sources/label` | JSON | 改名 |
| | `POST /api/custom-sources/enabled` | JSON | 启停 |
| | `POST /api/custom-sources/import-url` | JSON | 在线导入 |
| | `GET /api/custom-sources/repo` | JSON | 社区仓库信息 |
| | `POST /api/custom-sources/repo/sync` | JSON | 同步仓库 |
| | `POST/DELETE /api/custom-sources/repo/proxies` | JSON | 代理池增 / 删 |
| | `POST /api/custom-sources/repo/proxies/update` | JSON | 更新代理 |
| | `POST /api/custom-sources/repo/settings` | JSON | 自动同步设置 |
| 系统 | `POST /api/open-folder` | JSON | 资源管理器定位 |
| | `POST /api/open-folder/claim` | JSON | Session 0 认领 |

## 健康与源

### `GET /api/health`

无参数。壳启动闸门与客户端状态点都靠它。

```json
{
  "ok": true,
  "sources_count": 12,
  "api_version": 2,
  "version": "1.1.6",
  "musicdl_version": "..."
}
```

| 字段 | 含义 | 客户端用法 |
| --- | --- | --- |
| `ok` | 服务存活 | 探活闸门 |
| `sources_count` | 已注册源数量 | 展示；取源失败时为 0 |
| `api_version` | 接口契约版本 | 断言与前端 `EXPECTED_API_VERSION` 一致 |
| `version` | 服务端程序版本 | **仅展示排查**，不做兼容判断 |
| `musicdl_version` | musicdl 发行包版本 | **仅展示排查** |

### `GET /api/sources`

无参数。返回全部源与自定义源展示信息。

| 字段 | 含义 |
| --- | --- |
| `sources` | 全部已注册源（机器名） |
| `defaults` | 推荐默认源（咪咕/QQ/酷我/千千/B站） |
| `domestic` / `overseas` | 国内 / 海外分区 |
| `labels` | 注册名 → 中文展示名，覆盖全部启用中的自定义源 |
| `custom` | 自定义源注册名列表（含已禁用），用于挂「自定义」徽标 |
| `custom_groups` | 按脚本文件分组：`{file, kind, repo, title, sources:[{name,label,platform}]}` |

判「是不是自定义源」只认 `custom` 表，不要用 `labels` 的键——已禁用源仍在 `custom` 里但从 `labels` 缺席。

## 搜索

### `POST /api/search`（SSE）

多源并发搜索，逐批推送结果。

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `keyword` | string | 必填 | 搜索词；空串返回 400 |
| `sources` | string[] | 咪咕/网易云/QQ/酷我/千千 5 源 | 指定源机器名 |
| `quality` | string | `128` | `all` / `highest` / `320` / `128`；非法值返回 400 |
| `search_result_mode` | string | 配置值 | `source`（按源整批）/ `url`（解析攒批边搜边显）/ `song`（逐首，暂缓） |

音质档位为两层裁剪：先按 `quality` 设码率上限，再对结果做硬校验（容差 12% + 8kbps，避免误杀贴着上限的正常结果）。选 `128` 时不会下载到超限文件。

SSE 事件类型：

| `type` | 时机 | 关键字段 |
| --- | --- | --- |
| `start` | 搜索开始 | `keyword`、`sources`、`quality` |
| `songs` | 增量批次（url 模式） | `source`、`songs[]`、`quality_fallback`、`fallback_kbps` |
| `source` | 单源完成（source 模式） | `source`、`songs[]`、`elapsed`、`dropped`、`quality_fallback` |
| `source_error` | 单源失败 | `source`、`error`、`elapsed` |
| `done` | 全部结束 | `elapsed` |
| `error` | 流级错误 | `error` |

`quality_fallback=true` 表示该源没有目标档位资源、已降级。`data: [DONE]` 为结束标记（客户端也可按流关闭判定）。

```bash
curl -N -X POST http://127.0.0.1:52341/api/search \
  -H 'Content-Type: application/json' \
  -d '{"keyword":"晴天","sources":["MiguMusicClient","NeteaseMusicClient"],"quality":"128"}'
```

`-N` 关闭 curl 缓冲，否则看不到逐批事件。验证：先出 `start`，再有若干 `songs`/`source`，末尾 `done` + `[DONE]`。

### `POST /api/search/suggest`

联想词。直连酷我热词，**失败静默返回空列表**（不阻断搜索框）。

### `POST /api/parse_playlist`

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 必填 | 歌单分享链接 |
| `sources` | string[] | `["NeteaseMusicClient"]` | 解析所用源 |

## 下载

### `POST /api/download`（SSE）

批量下载，完成后自动搬运到配置的目标目录。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `songs` | object[] | 搜索结果条目**原样回传** |
| `play_cache` | bool | 是否进播放缓存（即点即放） |
| `stream_mode` | bool | 流式模式，仅 `play_cache=true` 时生效 |

**条目必须原样回传**：下载依赖 `source` + 各源内部标识字段（如 `identifier`、`ext`），删改字段会导致解析失败。典型做法是把 `/api/search` 返回的 `songs[]` 整条塞进 `songs`。

SSE 事件在下载进度、逐首完成、批量结算时推送 `item`；结束标记 `None` 关流。错误走 `{"type":"error"}`。

## 测速

### `POST /api/speedtest`（SSE）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `region` | string | `domestic` / `overseas` / `all` |
| `sources` | string[] | 显式指定源（与 `region` 二选一） |

### `GET /api/speedtest/summary`

毫秒级只读，返回最近一轮结果与运行状态。服务端每 24 小时按配置范围自动测速，忙碌超 30 分钟（`BUSY_STALE_SEC=1800`）视为挂死并兑底清零。

## 缓存与本地文件

### `GET /api/cache-file`

前端 `<audio>` 实际播放地址。`cache_name` 由 `/api/download` 的 `item` 事件回传。

| 参数 | 说明 |
| --- | --- |
| `name` | 纯文件名，须 `qsmcache_` 前缀，拒绝路径分隔与 `..` |

- **Range 支持**：`conditional=True`，浏览器拖进度条按需拉片段（206），不必整首下完
- **`.part` 双向回退**：请求成品名但只有 `.part` → 服务半成品（下载中）；请求 `.part` 但成品已定稿 → 服务成品（前端挂着的 `.part` 地址后续 Range 不 404）
- **404 常见原因**：缓存文件刚被下载流程剪切到正式目录；前端收到 404 会自动重试一次完整播放流程
- 非法文件名（含路径穿越 / 无前缀）→ 400 `{"error":"非法的缓存文件名"}`

### `GET /api/local-file`

下载列表点播本地文件，不走播放缓存。

| 参数 | 说明 |
| --- | --- |
| `path` | 绝对路径；`expanduser().resolve()` 后须在白名单目录内 |

白名单与 `/api/open-folder` 同一套：下载根目录、缓存目录、用户配置的目标目录。缺失参数 400，路径非法 400，越界 403，文件不存在 404。支持 Range。

### `DELETE /api/local-file`

删除本地媒体文件（转码管理页「单个删除」）。

- 请求体 `{"path": "..."}`；校验同 `GET`
- 若文件是运行中转码任务的源：**先取消任务并终止 ffmpeg 进程**，再删（否则 Windows 上句柄占用导致失败）
- 文件被占用（转码/播放中）→ 409 `{"error":"文件被占用（正在转码/播放），稍后再试"}`
- 成功返回 `{"ok": true}`

### `GET /api/cache-stat` · `POST /api/cache-clean` · `POST /api/cache-release`

| 接口 | 返回 | 说明 |
| --- | --- | --- |
| `GET /api/cache-stat` | `{count, bytes}` | 统计 `qsmcache_*` 文件数与总字节 |
| `POST /api/cache-clean` | `{deleted, freed, failed}` | 清空缓存；被占用文件计入 `failed` 而非报错 |
| `POST /api/cache-release` | `{ok, released}` | 定向释放：仅当该曲已正式下载（history 有记录）才删缓存副本 |

`cache-clean` 的 `failed>0` 是正常的（Windows 上正在播放/下载的文件删不掉），下次清理或重启服务端后自然可删。

## 历史

### `GET /api/history`

下载记录倒序分页（SQLite `history.db`，服务端权威）。

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `offset` | `0` | ≥0 |
| `limit` | `200` | 1–500，超出钳制 |
| `with_keys` | `false` | `=1` 额外返回全量已成功 `song_key` 集合（不受分页窗口限制，前端「已下载」判定用） |

`offset/limit` 非整数 → 400；数据库错误 → 500。

### `DELETE /api/history`

清空下载记录——**仅清记录，不动磁盘文件**（与前端「清空」按钮语义一致）。返回 `{cleared: N}`。

### `DELETE /api/history/<id>`

删除单条。记录不存在 → 404；成功 `{"ok": true}`。

## 转码

转码是任务式接口：提交后排队，异步执行，按 `status` 轮询。

| 接口 | 说明 |
| --- | --- |
| `GET /api/transcode/tasks` | 任务列表（含 `status`） |
| `POST /api/transcode` | 提交任务 |
| `DELETE /api/transcode/tasks/<jid>` | 删除任务；`running` 会先取消 |
| `POST /api/transcode/tasks/<jid>/retry` | 重试失败任务 |
| `POST /api/transcode/tasks/cancel-all` | 取消全部（`running` 终止进程、`queued` 标记取消） |
| `DELETE /api/transcode/output/<jid>` | 删除产物；`status != done` 时拒绝 |
| `GET /api/transcode/thumbnail` | 缩略图文件 |
| `POST /api/transcode/files` | 文件列表 |
| `POST /api/transcode/files/register` | 注册文件 |
| `POST /api/transcode/meta` | 读取元数据 |

任务状态：`queued` → `running` → `done` / `failed` / `canceled`。删除正在 `running` 的任务会同时终止 ffmpeg 进程。

## 配置

### `GET /api/settings`

返回完整配置快照（部分关键字段）：

| 字段 | 含义 |
| --- | --- |
| `download_target` / `download_target_resolved` | 目标目录原值 / 解析后 |
| `download_dir` | 下载根目录 |
| `download_target_ok` / `download_target_error` | 目标目录当前是否可用 / 错误原因 |
| `speedtest_region` | 测速范围 |
| `cache_limit_mb` | 缓存上限（默认 500，0 不限制） |
| `cache_ttl_hours` | 播放缓存有效期（0 关闭 TTL） |
| `search_size_per_source` | 每源结果条数（1–50，默认 5） |
| `search_result_mode` / `search_result_modes` | 当前展示方式 / 可选值 |
| `transcode_*` | 转码参数（target/acodec/abitrate/vcodec/vbitrate/fps/vres/force、目录、线程、GPU） |

`download_target_ok=false` 表示保存后目录变得不可用（盘被拔 / NAS 离线），前端据此提示，不必等下载失败。

### `POST /api/settings`

**部分更新**：只改传上来的字段。设置页分两次提交（改目录 / 改测速范围），若不传 `download_target` 不会清空它。

| 字段 | 校验 |
| --- | --- |
| `download_target` | 保存前实际写探测文件验证可写（`create=True`）；`null` 表示不再搬运；不可写 → 400 带 `error` 与 `download_target` |
| `speedtest_region` | 仅 `domestic` / `overseas` / `all`，否则 400 |
| `cache_limit_mb` | ≥0 整数（0 不限制），否则 400 |

响应含 `message`（各字段变更说明拼成）。完整环境变量见[配置项](/projects/qsm/reference/02-configuration.html)。

## 自定义音源

| 接口 | 字段 / 说明 |
| --- | --- |
| `GET /api/custom-sources` | 列表（含启用状态、展示名、来源） |
| `POST /api/custom-sources` | `{filename, content, force?, display_name?}` 导入脚本 |
| `DELETE /api/custom-sources` | `{file}` 删除 |
| `POST /api/custom-sources/label` | `{file, label}` 改名 |
| `POST /api/custom-sources/enabled` | `{file, enabled}` 启停 |
| `POST /api/custom-sources/import-url` | `{url, force?, display_name?}` 在线导入 |
| `GET /api/custom-sources/repo` | 社区仓库信息 |
| `POST /api/custom-sources/repo/sync` | 同步仓库 |
| `POST /api/custom-sources/repo/proxies` | `{url}` 添加代理 |
| `POST /api/custom-sources/repo/proxies/update` | `{index, url}` 更新代理 |
| `DELETE /api/custom-sources/repo/proxies` | `{index}` 删除代理 |
| `POST /api/custom-sources/repo/settings` | `{auto_sync}` 自动同步开关 |

改名/启停/导入后，`/api/sources` 的 `labels` 与 `custom_groups` 由 loader 缓存失效链路即时刷新。

## 系统

### `POST /api/open-folder`

在资源管理器中定位文件/目录。

| 字段 | 说明 |
| --- | --- |
| `path` | 路径，须在白名单内 |
| `select` | `true` 且是文件时，选中该文件 |

服务运行在 Session 0（Windows 服务模式）时无法直接弹桌面窗口，请求会**入队等待客户端认领**。

### `POST /api/open-folder/claim`

客户端认领并执行队列中待处理的定位请求。

## 请求链路

一次「搜索 → 试听 → 下载」的完整调用链：

```text
前端                        后端（musicdl-server）              外部
 │ POST /api/search ────────▶ 多源并发（线程池） ───────────▶ 各音乐源 API
 │ ◀── SSE start/songs/source ─ 增量批次 + 质量裁剪 ◀───────── 源站响应
 │
 │ GET /api/cache-file?name=… ─▶ 播放缓存下发（Range 206）
 │   └─ 只有 .part？服务半成品；成品已定稿？服务成品
 │
 │ POST /api/download ───────▶ 按条目 source+identifier 下载 ─▶ 源站音频
 │ ◀── SSE item/progress ───── 逐首进度 + 批量结算
 │                              └─ 完成后搬运到 download_target
 │
 │ GET /api/history?with_keys=1 ▶ SQLite 记录（已下载判定）
```

关键点：

- 搜索与下载**共用同一条源标识链**：搜索结果的 `source` 与内部标识字段必须原样带回下载
- 播放缓存与正式下载**共用音频文件**：下载完成会把缓存文件剪切到目标目录，所以缓存 404 后可自动重试
- 历史是**服务端权威**：前端「已下载」判定靠 `with_keys=1` 的全量 key 集合，不看分页窗口

## 快速上手

```bash
BASE=http://127.0.0.1:52341

# 健康检查与源列表
curl $BASE/api/health
curl $BASE/api/sources

# SSE 搜索（-N 关缓冲）
curl -N -X POST $BASE/api/search \
  -H 'Content-Type: application/json' \
  -d '{"keyword":"晴天","sources":["MiguMusicClient","NeteaseMusicClient"],"quality":"128"}'

# 读配置 / 改测速范围（部分更新，不动下载目录）
curl $BASE/api/settings
curl -X POST $BASE/api/settings -H 'Content-Type: application/json' \
  -d '{"speedtest_region":"domestic"}'

# 缓存统计与清理
curl $BASE/api/cache-stat
curl -X POST $BASE/api/cache-clean

# 历史第一页 + 全量已下载 key
curl "$BASE/api/history?offset=0&limit=200&with_keys=1"
```

验证：`health` 返回 `ok=true` 且 `api_version=2`；`search` 逐批出 `data:` 行、末尾 `done` + `[DONE]`；`settings` 改完再 GET 可见新值且 `download_target` 未变。

## 故障排查

### 搜索没有结果 / 某源一直失败

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 所有源都 `source_error` | `/api/health` 的 `sources_count` 是否为 0 | 为 0 说明源注册失败，查自定义源脚本与依赖安装 |
| 单源失败、其他正常 | 流内 `source_error.error` | 设计如此，单源失败不影响其他源；换源或等待源站恢复 |
| 选了 128 却出 FLAC | 结果 `quality_fallback` | 该源无 128 档位已降级；选 `320`/`all` 或换源 |
| 首搜很慢 | 是否首次真实搜索 | 首次需构造 musicdl 客户端，后续命中预热缓存 |
| 结果条数太少 | `search_size_per_source` | 在设置里调大（1–50），单源搜索会变慢 |

### 播放 404 / 拖不动进度条

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| `/api/cache-file` 404，`error` 含「已被剪切走」 | 该曲是否已正式下载 | 前端会自动重试完整播放流程；正常现象 |
| 文件名参数报 400 | `name` 是否 `qsmcache_` 前缀、纯文件名 | 去掉路径与 `..`，只传缓存文件名 |
| 拖动进度条无声 | 浏览器是否发 Range | 服务 `conditional=True` 支持 206；换浏览器或清缓存重试 |
| 请求 `.part` 却拿到成品 | 成品是否已定稿 | `.part` 双向回退是刻意设计，不是错误 |

### 下载与文件操作

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 下载条目解析失败 | 回传条目是否原样 | 必须保留 `source` 与各源内部标识字段 |
| 下载完没搬运 | `download_target_ok` | false 说明目标目录不可写/离线，重新保存有效目录 |
| 删除本地文件 409 | 文件是否正在转码/播放 | 等任务结束，或先取消转码任务再删 |
| `/api/local-file` 403 | 路径是否在白名单 | 只接受下载根目录/缓存目录/配置的目标目录下的文件 |
| `cache-clean` 有 `failed` | 文件是否被占用 | 正常；下次清理或重启服务端后再清 |

### 请求被拒（403 / 连不上）

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 浏览器调用 403 | 请求是否带 `Origin` | 带 Origin 时须在白名单；桌面原生客户端不发 Origin 不受影响 |
| 用域名访问被拒 | `Host` 头是否本机回环名 | DNS rebinding 防护，须用 `127.0.0.1`/`localhost` 访问 |
| 局域网设备连不上 | 绑定地址 | 服务仅绑回环，设计为单机使用；不要改绑 0.0.0.0 暴露端口 |
| `api_version` 断言失败 | 前端期望值 vs `/api/health` | 版本不兼容，升级前端或后端使之一致 |

## 注意事项

- **下载条目必须原样回传**：依赖 `source` + 各源内部标识字段，删改会导致解析失败
- **改接口契约要递增 `api_version`**：仅结构不兼容时 +1；`version`/`musicdl_version` 只用于展示排查
- **无认证 + 仅回环是安全前提**：Host/Origin 白名单是防护层，但不要把端口改绑后暴露到局域网/公网
- **SSE 参数错误走 JSON 400、运行错误走流内事件**：客户端两种都要处理，不能只看 `data:` 行
- **配置是部分更新**：`POST /api/settings` 不传的字段保持不变，清空目录要显式传 `null`
- **本页是分组速查，字段级权威以 `routes/` 蓝图为准**：源码在 `src-modular/qsm_server/routes/`

---
layout: DocLayout
sidebar: false
title: 'HTTP 接口参考'
tagline: '全部接口：方法、路径、请求体、SSE 事件、典型响应与分组'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇是后端服务（musicdl-server）对外 HTTP API 的速查表。服务默认监听 `127.0.0.1:52341`，**无认证**；前端与本机程序都可直接调用。接口实现在 `src-modular/qsm_server/routes/`（11 个蓝图），领域逻辑在其下的领域层。运行与部署见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)。

## 核心特性

### 接口总览

| 分组 | 接口 | 说明 |
| --- | --- | --- |
| 健康与源 | `GET /api/health` | `ok`、`sources_count`、`api_version`、`version`、`musicdl_version` |
| | `GET /api/sources` | 全部源 + 国内/海外分区 + 推荐默认源 + 自定义源 labels/custom/custom_groups |
| 搜索 | `POST /api/search`（SSE） | 多源并发搜索；`keyword` 必填，`sources` 缺省回落咪咕/网易云/QQ/酷我/千千 5 源，`quality` 缺省 `128` |
| | `POST /api/search/suggest` | 搜索联想词（直连酷我热词，失败静默返回空列表） |
| | `POST /api/parse_playlist` | 解析歌单分享链接 |
| 下载 | `POST /api/download`（SSE） | 批量下载，条目原样回传搜索结果；逐首批量结算推 `item`，完成自动搬运目标目录 |
| 测速 | `POST /api/speedtest`（SSE） | 手动测速，`region`（domestic/overseas/all）或显式 `sources` |
| | `GET /api/speedtest/summary` | 最近一轮结果与运行状态，毫秒级只读 |
| 缓存 | `GET /api/cache-file` | 播放缓存下发（Range + `.part` 半成品回退，即点即放的音频源） |
| | `GET/DELETE /api/local-file` | 已下载文件直读 / 删除（白名单路径） |
| | `GET /api/cache-stat` · `POST /api/cache-clean` · `POST /api/cache-release` | 缓存统计 / 清空 / 释放 |
| 历史 | `GET/DELETE /api/history` · `DELETE /api/history/<id>` | 下载历史（SQLite，分页查询、删除） |
| 转码 | `POST /api/transcode` · `GET /api/transcode/tasks` · `POST /api/transcode/files` 等 10 个 | 任务提交 / 排队 / 重试 / 取消 / 产物与缩略图 |
| 配置 | `GET/POST /api/settings` | 下载目录、测速范围等，支持部分更新；目标目录保存前实际写探测文件验证可写 |
| 自定义音源 | `/api/custom-sources` 系列 11 个 | 导入 / 启停 / 改名 / 删除 / 在线导入 / 社区仓库同步 / 代理池管理 |
| 系统 | `POST /api/open-folder` · `POST /api/open-folder/claim` | 资源管理器定位（Session 0 服务模式下入队等认领） |

### SSE 约定

- 事件流以 `data: <JSON>` 推送进度，`data: [DONE]` 结束。
- 参数校验失败走普通 JSON `400`；流内错误走 `{type:"error"}` 事件。
- 单源失败不影响其他源。
- 前端在 Tauri 下的 SSE 解析注意见[架构与请求链路](/projects/qsm/dev/01-architecture.html)。

### 典型响应样例

`/api/health`（健康检查，壳启动闸门与状态点都靠它）：

```json
{"ok": true, "api_version": 2, "version": "1.1.6", "musicdl_version": "...", "sources_count": 12}
```

`/api/search`（SSE，逐批推送，`-N` 关缓冲）：

```
data: {"type":"result","source":"MiguMusicClient","songs":[...]}
data: {"type":"result","source":"NeteaseMusicClient","songs":[...]}
data: [DONE]
```

`/api/sources`（源列表，含国内 / 海外分区与自定义源）：

```json
{"domestic": [...], "overseas": [...], "recommended": [...], "custom": [...]}
```

参数校验失败走普通 JSON `400`（`{"ok": false, "error": "..."}`）；流内错误走 `{"type":"error"}` 事件。各接口字段的权威定义以 `routes/` 蓝图为准。

### 通用约定

- 请求体为 JSON（`Content-Type: application/json`）。
- Host / Origin 有白名单防护（见[安全与限制](/projects/qsm/reference/04-security-and-limits.html)）。
- 接口契约版本 `api_version = 2`，经 `/api/health` 下发；客户端断言同值。

## 使用场景

- **健康检查/探活**：`curl /api/health`，壳启动闸门与客户端状态点都靠它。
- **搜索+下载链路**：`POST /api/search` 拿结果 → 条目原样回传 `POST /api/download`。
- **读取配置/测速结果**：`GET /api/settings`、`GET /api/speedtest/summary`。
- **批量管理**：历史分页查询、缓存清理、转码任务管理。

## 快速上手

```bash
# 健康检查与源列表
curl http://127.0.0.1:52341/api/health
curl http://127.0.0.1:52341/api/sources

# SSE 搜索（注意 -N 关闭缓冲）
curl -N -X POST http://127.0.0.1:52341/api/search \
  -H "Content-Type: application/json" \
  -d '{"keyword":"晴天","sources":["MiguMusicClient","NeteaseMusicClient"],"quality":"128"}'
```

验证：health 返回 `ok=true`；search 逐批返回 `data:` 行，末尾 `data: [DONE]`。

## 配置

端口与地址：默认 `127.0.0.1:52341`，`BACKEND_PORT` 可覆盖（优先级高于 `conn.SERVER_PORT`）。不存在认证令牌或 API key；完整环境变量见[配置项](/projects/qsm/reference/02-configuration.html)。

## 注意事项

- **下载条目必须原样回传**：依赖 `source` + 各源内部标识字段，删改会导致解析失败。
- **改接口契约要递增 `api_version`**：仅结构不兼容时 +1；`version`/`musicdl_version` 只用于展示排查。
- **无认证 + 仅回环是安全前提**：不要把端口暴露到局域网/公网。
- 各接口的参数级细节以源码 `routes/` 蓝图为准，本表为分组速查，不替代源码。

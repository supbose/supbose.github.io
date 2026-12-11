---
layout: DocLayout
sidebar: false
title: '数据模型与文件布局'
tagline: '数据目录结构、config.json、history.db、SongInfo 与缓存/转码产物'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲数据落在哪里、以什么结构存储。QSM 的数据分两侧：**壳侧偏好**在 `%LOCALAPPDATA%\qsm\` 与 localStorage，**服务端业务数据**在 `%ProgramData%\qsm\`（Windows）或 `~/.qsm\`（其它平台）。配置项的值见[配置项](/projects/qsm/reference/02-configuration.html)。

## 核心特性

### 服务端数据目录

Windows 默认 `%ProgramData%\qsm\`（SYSTEM 服务下 `Path.home()` 会解析到 System32，故不用 home）；其它平台 `~/.qsm\`：

| 路径 | 内容 |
| --- | --- |
| `downloads/` | 下载暂存根目录（按源分文件夹） |
| `cache/` | 播放缓存（`qsmcache_*`） |
| `config.json` | 用户配置（单对象全量读写） |
| `history.db` | 下载历史（SQLite，UPSERT 语义） |
| `speedtest.json` / `speedtest/` | 测速结果 / 测速专属临时目录 |
| `custom_sources/` | 自定义音源脚本（`_repo_*.js` 为社区同步） |
| `logs/server.log` | 轮转日志（5MB × 3） |

### 壳侧文件

| 路径 | 内容 |
| --- | --- |
| `%LOCALAPPDATA%\qsm\backend-url.txt` | 设置页「API 地址」落盘（壳侧真源） |
| `%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log` | 壳日志（按日轮转，panic 也写这里） |
| `%LOCALAPPDATA%\qsm\player-cache\` | 播放器本地转码产物缓存 |
| localStorage（`qsm_theme` 等） | 主题、连播、歌词样式等「本机」偏好 |

### SongInfo（搜索结果对象）

搜索/下载接口传递的歌曲对象关键字段：`source`（源客户端类名）、`identifier`（源内标识）、标题、作者、专辑、`duration`、`size`、码率相关字段等。各源的内部标识字段必须原样回传，删改会导致下载解析失败。准确字段集以 `src-modular/qsm_server/` 的 schema 与 musicdl 的 SongInfo 定义为准。

## 使用场景

- **备份**：拷贝整个 `%ProgramData%\qsm\`（配置、历史、缓存、自定义源）与 `%LOCALAPPDATA%\qsm\`（壳偏好、播放器缓存）。
- **排查下载历史**：`history.db` 是 SQLite，可用任意 SQLite 工具查询；写入走 UPSERT 语义。
- **并行调试**：设 `QSM_DATA_DIR` 指向独立目录，不碰默认数据。
- **查看日志**：服务端 `logs/server.log`（5MB×3 轮转），壳侧按日日志。

## 快速上手

```bash
# 查看下载历史（需要 sqlite3）
sqlite3 "%ProgramData%\qsm\history.db" ".tables"

# 查看服务端日志尾部（package.json 的 pnpm logs）
powershell -command "Get-Content '%ProgramData%\qsm\logs\server.log' -Tail 30"
```

验证：能列出历史表、看到最近日志行。

## 配置

数据目录来源优先级：`QSM_DATA_DIR` 环境变量 > 默认 `%ProgramData%\qsm`（Windows）/ `~/.qsm`（其它）。默认下载目录不由服务端推算，而是壳计算后下发（服务端跑在 SYSTEM 账户下算不出正确用户目录）。

## 注意事项

- **SYSTEM 服务下 `Path.home()` 不可用**：数据目录固定 `%ProgramData%\qsm`，不要改成 home 路径。
- **下载中的 `.part` 不参与缓存 LRU**：容量清理按最旧优先，半成品文件受保护。
- **config.json 单对象全量读写**：部分更新由 `/api/settings` 在服务端合并，不要手工并发写。
- 升级前备份清单见[升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)。

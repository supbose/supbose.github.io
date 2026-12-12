---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: '壳侧与后端侧环境变量全表、默认值、来源文件、config.json 主要键'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇汇总两个构建单元的可配置项。**壳侧（Rust）**变量由 `src-tauri` 读取，控制后端拉起、端口、更新器；**后端侧（Python）**变量由 `src-modular` 读取，控制监听、数据目录、代理与社区源同步。用户日常设置写入的 `config.json` 在文末单列。数据落点见[数据模型与文件布局](/projects/qsm/reference/03-data-model.html)。

## 核心特性

### 壳侧环境变量（`src-tauri`）

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `QSM_BACKEND_URL` | 空 | 外部后端地址；设置后壳不再自启动，只连该地址 |
| `BACKEND_PORT` / `QSM_BACKEND_PORT` | `52341` | 后端端口覆盖（前者优先），与前端 / 服务端同名变量对齐 |
| `QSM_SERVER_AUTOSTART` | 开 | 自启动总开关（`0`/`false`/`off`/`no` 关闭） |
| `QSM_SERVER_EXE` | exe 同级 `qsm-server.exe` | 服务端可执行文件完整路径 |
| `QSM_SERVER_SERVICE_NAME` | `QsmServer` | 壳管理的 Windows 服务名；对齐已部署的 `QsmMusicDlServer` 需显式设置 |
| `QSM_USE_SERVICE` | 开 | 设 `0` 跳过服务路径、强制纯进程兜底（避开管理员/UAC） |
| `QSM_NSSM_PATH` | exe 同级 → PATH | nssm.exe 路径（注册服务用） |
| `QSM_SERVER_READY_TIMEOUT` | `20` | 后端就绪等待上限（秒） |
| `QSM_FFMPEG` | 空 | 显式指定随包 ffmpeg 路径 |
| `QSLTD_UPDATER` | 同目录 `launcherclient.exe` | 更新器路径兜底（开发环境） |
| `QSLTD_FROM_UPDATER` | 空 | 更新器拉回标记，置位则跳过更新检测防循环 |
| `VITE_BACKEND_PORT` | 仅 dev 生效 | 前端开发态兜底端口（`.env.local` 可配，生产构建不注入） |

### 后端侧环境变量（`src-modular`）

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BACKEND_PORT` | `52341` | 监听端口覆盖（优先级高于 `conn.SERVER_PORT`） |
| `QSM_DATA_DIR` | 空 | 数据目录逃生口：并行调试时指定独立目录，不碰默认 `%ProgramData%\qsm` |
| `QSM_PROXY` | 空 | 唯一生效的代理变量（其余系统代理变量启动期被强制清空） |
| `QSM_LX_REPO_URL` | `https://github.com/pdone/lx-music-source` | 洛雪社区源仓库地址 |
| `QSM_LX_REPO_BRANCH` | 仓库默认分支 | 社区源仓库分支 |
| `QSM_LX_REPO_AUTO_SYNC` | 开 | 设 `0`/`false`/`no` 关闭启动期自动同步 |
| `MUSICDL_WORK_DIR` / `QSM_WORK_DIR` | 由 bootstrap 注入 | 服务自动导出给 musicdl，无需手设 |

NSSM 服务形态额外固化 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1`（修 SYSTEM 账户下 stdout GBK 乱码）。

### config.json 主要键（DEFAULT_CONFIG）

`download_target`（搬运目标目录，空 = 不搬运）、`speedtest_region`（默认 domestic）、`cache_limit_mb`（500）、`cache_ttl_hours`（24）、`search_size_per_source`（5，1~50）、`search_result_mode`（source/url/song，默认 url）、`transcode_auto / target / acodec / abitrate / vcodec / vbitrate / fps / vres / force / gpu / dir / threads / audio_threads`（转码档案，默认 mp3@320、h264、跟随源、GPU auto、3 线程）。

## 使用场景

- **临时换端口**：设 `BACKEND_PORT`，三处默认值（`config.rs` / `config.js` / `conn.py`）都对齐 52341。
- **并行调试不碰生产数据**：设 `QSM_DATA_DIR` 指向独立目录。
- **只连远端后端**：设 `QSM_BACKEND_URL`，壳跳过自启动。
- **走代理**：只认 `QSM_PROXY`，系统代理变量启动期被清空。

## 快速上手

```bash
# 临时用 52342 端口起后端
BACKEND_PORT=52342 py -3.14 src-modular/app.py

# 指定独立数据目录（并行调试）
QSM_DATA_DIR=D:\tmp\qsm-debug py -3.14 src-modular/app.py
```

验证：`curl http://127.0.0.1:52342/api/health` 返回 ok。

## 配置

优先级的共同约定：环境变量优先级高于代码常量（如 `BACKEND_PORT` > `conn.SERVER_PORT`）；关闭类变量普遍接受 `0`/`false`/`off`/`no`。设置页「保存后立即生效」的项无需重启；涉及环境变量或启动期行为的改动需要重启。

## 环境变量的读取方与生效时机

同为"环境变量"，读取方不同、生效时机也不同，混用会导致"设了没反应"：

| 变量 | 读取方 | 生效时机 | 不生效的典型原因 |
| --- | --- | --- | --- |
| `QSM_BACKEND_URL` | 壳（Rust） | 壳启动时 | 运行中改设置页 API 地址走的是 `backend-url.txt`，不是这个变量 |
| `BACKEND_PORT` | 后端 `conn.py` + 壳 + 前端 dev | 进程启动时 | 改完没重启后端；或只改了一处常量 |
| `QSM_DATA_DIR` | 后端 `bootstrap` | 进程启动时 | 已有进程仍用旧目录，需重启 |
| `QSM_PROXY` | 后端启动期 | 进程启动时 | 运行期无法热切换，需重启 |
| `QSM_LX_REPO_*` | 后端 customsources | 相关操作触发时 | auto_sync 改动要在下次启动/手动同步才生效 |
| `VITE_BACKEND_PORT` | 前端 Vite | **仅 dev 构建** | 生产构建不注入，改它对发布包无效 |

关闭类变量（`QSM_SERVER_AUTOSTART`、`QSM_USE_SERVICE`、`QSM_LX_REPO_AUTO_SYNC` 等）统一接受 `0`/`false`/`off`/`no`，大小写不敏感。

## config.json 的写入语义

`config.json` 是**单对象全量读写**，但用户不该手工并发写——部分更新由服务端 `/api/settings` 合并：

```text
前端 POST /api/settings {"speedtest_region":"domestic"}
   │
   ▼
服务端只取请求里带了的那几个键，拼进 patch
   │
   ├─ download_target：如有，先 _check_target_dir(create=True) 写探测文件
   │     失败 → 400 带 error + download_target（是用户输入问题，不是服务端故障）
   ├─ speedtest_region：校验在 domestic/overseas/all 之内
   └─ cache_limit_mb：校验 ≥0 整数
   │
   ▼
合并进 config.json 的现有对象（未提交的键原样保留）
```

这就是为什么「改测速范围不会清空下载目录」——不带 `download_target` 的提交不会碰它；要关闭搬运必须显式传 `null`（服务端按清空处理）。

## 端口一致性的三处真源

端口默认值 52341 出现在三个文件，改一处漏两处会造成"客户端连 A、后端听 B"：

| 文件 | 用途 | 覆盖方式 |
| --- | --- | --- |
| `src-tauri/src/config.rs` | 壳拉起后端时拼 URL | `BACKEND_PORT` / `QSM_BACKEND_PORT` |
| `frontend/src/config.js` | 前端 dev 态兜底 | `VITE_BACKEND_PORT`（仅 dev） |
| `src-modular/conn.py` | 后端监听 | `BACKEND_PORT` |

生产环境的唯一真源是**壳经 `get_backend_info` 下发的 `base_url`**——前端运行期用它，不是编译期常量。所以临时换端口统一设 `BACKEND_PORT`，别改任何源码常量。

## 注意事项

- **`VITE_BACKEND_PORT` 只在 dev 生效**：生产端口唯一真源是壳经 `get_backend_info` 下发的 `base_url`，避免本机调试端口混进发布包。
- **代理语义特殊**：启动期强制清空 `http_proxy` 等系统代理并置 `NO_PROXY=*`（否则不可达代理会让全部源静默失败）；需要代理只认 `QSM_PROXY`。
- **默认服务名不一致**：壳默认 `QsmServer` vs install.bat 的 `QsmMusicDlServer`，见上表。
- 完整运行形态参数见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)。

---
layout: DocLayout
sidebar: false
title: '架构与请求链路'
tagline: '三层结构、进程模型、搜索→下载数据流、SSE、后端模块划分'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲 QSM 的整体架构与请求链路。产品分三层：**桌面壳（Rust/Tauri）→ 前端（Vue 3）→ 后端（Flask + musicdl）**，两个构建单元各有仓库。关键设计：Rust 壳**不中转业务数据**，前端 REST/SSE 直连后端。构建命令见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。

## 核心特性

### 三层结构

```text
qsm.exe（Tauri 壳，src-tauri/）
 ├─ splash / main / videoPlayer 三个窗口（frontend/ Vue 3）
 ├─ 启动监管：更新检测 → 拉起后端（服务/进程）→ /api/health 闸门
 ├─ 本地能力：ffmpeg 播放转码、asset:// 直读、托盘、打开文件夹
 └─ REST + SSE ──直连──▶ 127.0.0.1:52341 qsm-server.exe
                          routes/（11 蓝图）→ 领域层 → 基础层
                          → %ProgramData%\qsm\（数据、日志、配置）
```

### 进程模型

- 壳（Rust 主进程）与后端（Python 进程/服务）**是两个独立进程**；壳只做连接与状态展示，不承载业务。
- 启动顺序：更新检测 → 按「已注册服务 → nssm 注册 → 直接拉起 exe」确保后端就绪 → `/api/health` 闸门 → 显示主窗口。
- 运行期每 5 秒探活，连续 3 次失败置「已断开」，但**不 kill、不重启后端**（悄悄换实例比崩溃更难排查）。
- 下载/测速/转码是进程级后台任务，由后端 runner 启动，与窗口生命周期无关。

### 后端模块划分（`src-modular/qsm_server/`）

由 3700+ 行单文件 `src/server.py` 按职责重构，接口逐字等价，有 `verify_parity.py` 自动比对守护：

- **入口** `app.py`：只做初始化与启动，业务全在 `qsm_server` 包内。
- **分层**：`routes/`（11 蓝图，只解析请求组装响应）→ 领域层（speedtest / cache / history / transcode / quality / music…）→ 基础层（bootstrap / conn / config / security / sse）。
- 契约版本 `api_version=2`，服务端版本 `constants.py` 的 1.1.6。

### 为什么用 SSE 而非 WebSocket / 轮询

搜索、下载、测速都是**单向进度推送**（服务端 → 客户端），SSE 足够且更简单：基于 HTTP、可复用现有 REST 鉴权与网关、断线重连成本低。事件流 `data: <JSON>`、`data: [DONE]` 结束；流内错误 `{type:"error"}`。Tauri 下 WebView 的 SSE 解析有特殊处理（见前端代码 `frontend/src/api/`）。

## 使用场景

- **跟踪一次搜索**：前端 `POST /api/search` → 后端并发跑所选源 → 逐源/逐批推结果（每 3 首一批）→ `data: [DONE]`。
- **跟踪一次下载**：搜索结果条目原样回传 `POST /api/download` → 逐首下载 → 完成自动搬运目标目录。
- **浏览器/第三方接入**：直接调 REST/SSE，见[HTTP 接口参考](/projects/qsm/reference/01-api.html)。

## 快速上手

```text
典型流程（客户端 + 服务端如何配合）：
1. 启动：壳走更新检测 → 确保后端就绪 → /api/health 闸门 → 显示主窗口
2. 搜索：前端 POST /api/search（SSE），后端并发跑源、码率裁剪、逐批推回
3. 播放：<audio> 挂 /api/cache-file 或 asset:// 直读；视频独立窗口，需时壳内 ffmpeg 转码
4. 下载：条目原样回传 POST /api/download（SSE），逐首下载、搬运、可选自动转码
5. 测速：后端每 24h 自动一轮落盘，客户端启动只读 /api/speedtest/summary
```

## 配置

数据落点：服务端 `%ProgramData%\qsm\`（配置、历史、缓存、自定义源、日志），壳侧 `%LOCALAPPDATA%\qsm\`；端口真源 `conn.py` 的 `SERVER_PORT=52341`。详见[数据模型与文件布局](/projects/qsm/reference/03-data-model.html)与[配置项](/projects/qsm/reference/02-configuration.html)。

## 后端分层与模块职责

后端从 3700+ 行单文件 `src/server.py` 重构成包，接口逐字等价，靠 `verify_parity.py` 自动比对守护。`src-modular/qsm_server/` 分三层：

| 层 | 模块 | 职责 | 不该做什么 |
| --- | --- | --- | --- |
| 路由层 | `routes/`（12 蓝图：health/search/download/speedtest/cache/history/transcode/settings/custom_sources/suggest/open_folder） | 解析请求、组装响应、流式推送 | 不写业务逻辑 |
| 领域层 | `music` / `quality` / `speedtest` / `cache` / `history` / `transcode` / `customsources` / `security` / `sse` | 业务实现、状态维护、调度 | 不直接依赖 Flask 请求对象 |
| 基础层 | `bootstrap` / `conn` / `config` / `constants` | 目录初始化、端口、配置读写、常量 | 不含业务判断 |

入口 `app.py` 只做初始化与启动，业务全在包内。改接口后跑 `pnpm verify:modular`（即 `verify_parity.py --auto`），确保模块化版与旧单文件实现逐字等价，避免悄悄破坏契约。

## 关键设计决策与理由

| 决策 | 理由 | 代价 |
| --- | --- | --- |
| 壳不中转业务数据，前端直连后端 | 少一跳、SSE 流不经过 Rust、后端可独立部署 | 前端要知道后端地址；跨域靠 Origin 白名单 |
| 用 SSE 而非 WebSocket/轮询 | 单向进度推送足够；基于 HTTP、可复用 REST 鉴权与网关、断线重连成本低 | 只能服务端推客户端，双向交互要另走 POST |
| 后端模块化但保留 parity 守护 | 3700 行单文件难维护，重构又怕改坏接口 | 维护两套比对的复杂度 |
| 缓存文件名可推导、无索引表 | 少一个要保持一致的状态源 | 文件名规则变更要使旧缓存失效 |
| 后端崩溃不自愈 | 自动重启会掩盖反复崩溃根因 | 用户要手动重启 |

## 并发与线程模型

- **搜索**：`ThreadPoolExecutor` 并发跑所选源；`_quality_cap` 用全局引用计数 + 串行锁保护进程级档位表，单请求内多源仍并发
- **测速**：常驻守护线程每 24h 一轮（"距上次满 24h"而非固定钟点，免处理时区/夏令时/休眠）；忙碌超 30 分钟兑底清零
- **缓存 TTL**：守护线程每 1h 扫描；非阻塞锁保证同时只有一轮；读时也做单文件过期检查
- **.js 自定义源**：Node.js 子进程 worker，段错误/OOM 隔离、可自动重启
- **转码**：任务队列 + 并发上限（视频线程 / 音频线程分账）

## 注意事项

- **壳不拥有后端**：退出应用不 kill 后端、不调 `/api/shutdown`；崩溃只监控不自动重启，需用户在设置页手动重启。
- **端口默认值三处对齐**：`src-tauri/src/config.rs`、`frontend/src/config.js`、服务端 `conn.py` 都是 52341，临时改统一用 `BACKEND_PORT`。
- **CSP 与 asset 作用域收紧**：`script-src 'self'`；asset 协议默认只放开 `$DOWNLOAD/**`、`$HOME/**`，用户指定目录由前端 `register_asset_dir` 运行时登记（拒绝相对路径与 `..`）。
- **远端 API 时壳不探活**：`https://` 远端直接放行主界面，连通性由前端 fetch 判断。

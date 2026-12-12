---
layout: DocLayout
sidebar: false
title: '安装与首次启动'
tagline: '三种运行形态、首次启动生成的文件、三步上手与冒烟验证'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲怎么把 QSM 跑起来。QSM 有两个构建单元，因此可以只装桌面客户端（后端随包），也可以只部署后端，或两者都用源码跑。三种形态如下：

- **桌面安装包**（推荐给使用者）：`qsm.exe` 与 `qsm-server.exe` 同目录，安装即用，壳自动拉起并监管后端。
- **后端独立部署**（给二次开发者/服务化场景）：只跑 `qsm-server.exe` 或注册为 Windows 服务，本机程序直接调 HTTP API。
- **源码开发**（改代码时）：前端 `npm run dev:tauri`，后端 `py -3.14 src-modular/app.py`。

后端的完整部署参数见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)，构建命令见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。

## 核心特性

- **壳自动监管后端** — 启动期按「已注册服务 → nssm 注册服务 → 直接拉起进程」的顺序确保后端就绪，`/api/health` 通过才放行主窗口；连不上则停在「无法连接后端」窗口，可重试与诊断端口占用。
- **单实例** — 重复启动不新开窗口，而是还原/聚焦已有窗口并提示；`npm run dev:tauri` 前需先退出生产版 qsm，否则 dev 启动秒退。
- **三个窗口** — `splash`（启动过渡）、`main`（1600×900 最小值）、`videoPlayer`（独立播放器）。
- **状态点** — 主界面左下角绿点=后端已连接、红点=未连接；运行期每 5 秒探活，连续 3 次失败置「已断开」，但壳不会 kill 或重启后端。

## 使用场景

- **日常听歌下载**：装完即用，壳自动管后端，无需任何配置。
- **纯界面复用远端后端**：设置页改 API 地址连远端部署的 musicdl-server，此时壳跳过本机探活与自启动，连通性由前端判断。
- **本机程序调用**：只起后端，用 curl 或自己的程序调用 REST/SSE 接口。

## 快速上手

### 前置条件

| 形态 | 要求 | 说明 |
| --- | --- | --- |
| 桌面安装包（推荐） | Windows 10/11 x64 + WebView2 Runtime | 安装包可带 WebView2 检测 / 打包（`EnableWebView2Check`） |
| 源码起桌面端 | Node.js（含 npm）、Rust ≥ 1.77.2、Tauri 2 CLI | `cargo install tauri-cli`；`npm run dev:tauri` 前先退出生产版 |
| 源码起后端 | Python 3.14 | 用 Windows py launcher 锁版本（`py -3.14`） |
| 端口 | `127.0.0.1:52341` 空闲 | 被占用时统一用 `BACKEND_PORT` 覆盖，别单独改三处常量 |

### 环境要求

桌面端：Windows 10/11 x64 + WebView2 Runtime。源码构建另需 Node.js（含 npm）、Rust 工具链 ≥ 1.77.2、Tauri 2 CLI。后端源码运行需 Python 3.14。

### 安装（桌面端仓库）

```bash
# 方式一：直接运行 Inno Setup 打出的安装包（inno-build/Main.iss）
# 装完得到 qsm.exe + qsm-server.exe + ffmpeg + launcherclient.exe 同目录

# 方式二：源码起桌面开发环境（桌面端仓库根目录）
npm install
npm run dev:tauri      # 清 5173 端口占用 → cargo tauri dev
```

### 首次生成的文件

首次启动/下载后会在本机看到：

| 路径 | 内容 |
| --- | --- |
| `%LOCALAPPDATA%\qsm\backend-url.txt` | 设置页「API 地址」落盘（壳侧真源） |
| `%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log` | 壳日志（按日轮转，panic 也写这里） |
| `%LOCALAPPDATA%\qsm\player-cache\` | 播放器本地转码产物缓存 |
| `%ProgramData%\qsm\` | 后端数据目录（config.json、history.db、cache、logs 等） |
| `%USERPROFILE%\Downloads\qsm-download` | 默认下载目录（由壳计算下发） |

### 冒烟验证

```bash
# 后端健康检查（默认端口 52341）
curl http://127.0.0.1:52341/api/health
# 期望返回 ok=true、api_version=2、version、sources_count 等
```

桌面端验证：状态点变绿 → 搜索页输入歌名能出结果 → 点行内播放能试听。

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 后端就绪 | `curl http://127.0.0.1:52341/api/health` | `ok=true`、`api_version=2`、`sources_count` > 0 |
| 端口绑定 | `netstat -ano \| findstr :52341` | 监听在 `127.0.0.1` 回环，非对外 |
| 壳连接 | 看主界面左下角状态点 | 绿点=已连接；红点查[故障排查](/projects/qsm/dev/03-troubleshooting.html) |
| 数据落点 | 查看 `%ProgramData%\qsm\` | 生成 `config.json`、`history.db`、`cache\`、`logs\` |

## 配置

首次启动通常无需配置。需要调整时：

- 后端端口：三处默认都是 `52341`（`src-tauri/src/config.rs`、`frontend/src/config.js`、服务端 `conn.py`），临时改请统一用 `BACKEND_PORT` 环境变量，不要改常量。
- API 地址：设置页「关于 → API 地址」可填远端地址热切换，「恢复默认」回本机。
- 完整变量清单见[配置项](/projects/qsm/reference/02-configuration.html)。

## 启动时序与状态机

壳拉起后端的顺序是固定的，理解它能定位大多数「连不上后端」问题：

```text
qsm.exe 启动
  │
  ├─ 1. 更新检测（QSLTD_FROM_UPDATER 置位则跳过，防更新循环）
  │
  ├─ 2. 确保后端就绪（三选一，按顺序尝试）
  │     a. 已注册服务 QsmServer → 启动服务
  │     b. 未注册 → nssm 注册为服务再启动（QSM_USE_SERVICE=0 跳过）
  │     c. 服务路径失败 → 直接拉起 qsm-server.exe 进程兜底
  │
  ├─ 3. 轮询 /api/health（上限 QSM_SERVER_READY_TIMEOUT=20s）
  │     通过 → 进入主窗口；超时 → 停在「无法连接后端」窗口
  │
  └─ 4. 运行期每 5s 探活，连续 3 次失败置「已断开」
        （只改状态点，不 kill / 不重启后端）
```

| 状态 | 触发 | 壳的动作 | 用户能做什么 |
| --- | --- | --- | --- |
| 启动中 | 进程刚拉起 | 轮询 health | 等待，首次冷启动可达数秒 |
| 已连接 | health 通 | 显示主窗口，状态点绿 | 正常使用 |
| 已断开 | 连续 3 次探活失败 | 状态点红，**不自动恢复** | 设置页手动启动/重启后端 |
| 远端模式 | 设了 `QSM_BACKEND_URL` | 跳过探活与自启动，直接放行 | 连通性看前端 fetch 报错 |

关键：**壳不拥有后端**——退出应用不会 kill 后端进程，后端崩溃也不会被壳自动重启。这是刻意设计（自动重启会掩盖反复崩溃的根因），所以「重开客户端」不等于「重启后端」。

## 首次启动检查清单

按顺序确认，每项都有明确期望，避免"看起来起来了其实没就绪"：

| # | 检查 | 命令 / 位置 | 期望 |
| --- | --- | --- | --- |
| 1 | 端口监听 | `netstat -ano \| findstr :52341` | `127.0.0.1:52341`，**不是** `0.0.0.0` |
| 2 | 后端健康 | `curl http://127.0.0.1:52341/api/health` | `ok=true`、`api_version=2`、`sources_count>0` |
| 3 | 数据落点 | 看 `%ProgramData%\qsm\` | 生成 `config.json`、`history.db`、`cache\`、`logs\` |
| 4 | 壳日志 | `%LOCALAPPDATA%\qsm\logs\` 当日文件 | 无 panic、无后端启动失败堆栈 |
| 5 | 界面连通 | 主界面左下角状态点 | 绿点；红点按第 2 项重查 |
| 6 | 端到端 | 搜索页输歌名 → 行内播放 | 出结果且能试听 |

::: tip 冷启动耐心等
PyInstaller onefile 首次解压可达数秒，就绪上限 20s。反复双击只会起多个进程，不会更快。
:::

## 注意事项

::: tip 三步上手
打开应用 → 搜索 → 播放或下载。建议先跑一轮「设置 → 数据源测速」，搜索页会自动收敛到达标源。
:::

- **release 为 GUI 子系统**：无控制台，panic 与后端启动失败只进 `%LOCALAPPDATA%\qsm\logs\`，反馈问题请附当日日志。
- **壳不拥有后端**：退出应用不 kill 后端；后端中途崩溃壳只监控不自动重启，需用户在设置页手动重启。
- 遇到启动/连接问题时按[故障排查](/projects/qsm/dev/03-troubleshooting.html)的症状表逐项检查。

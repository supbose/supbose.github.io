---
layout: DocLayout
sidebar: false
title: '设置与自定义源'
tagline: '九个设置分区、本机偏好 vs 服务端配置、自定义音源与数据源一览'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲设置页的九个分区，以及怎么扩展内置列表之外的数据源。关键分界：**标注「本机」的偏好存 localStorage 或 `%LOCALAPPDATA%\qsm\`，其余写服务端 `%ProgramData%\qsm\config.json`**。配置项的技术清单见[配置项](/projects/qsm/reference/02-configuration.html)。

## 核心特性

### 设置分区一览

| 分区 | 设置项 | 存储位置 |
| --- | --- | --- |
| 关于 | 版本与后端状态、API 地址、后端操作 | 本机 / 服务端混合 |
| 显示 | 字号 / 边框透明度 / 圆角 / 字体 | 本机（localStorage） |
| 播放 | 播放模式 / 连播 / 歌词样式 / 缓存 | 本机 + 服务端 |
| 搜索 | 每源搜索条数 / 结果展示方式 / 面板展开 | 服务端 + 本机 |
| 转码 | 自动转码档案 | 服务端 |
| 下载目录 | 保存位置 | 服务端（写探测文件验证可写） |
| 数据源测速 | 测速范围与结果 | 服务端 |
| 自定义音源 | 导入与管理 | 服务端 |
| 提示 | 使用建议与版权声明 | — |

### 关于分区

- 显示应用版本（根 `package.json`）、musicdl 版本、后端状态绿/红点。
- **API 地址**：可填远端地址（如 `https://qsm.us.ci`）热切换，由壳落盘持久化；「恢复默认」回本机。
- **后端操作**：启动 / 停止 / 重启内置后端；「安装服务」经 UAC 提权注册 Windows 服务。

### 数据源平台一览

接入 musicdl 生态的 60+ 音乐数据源（服务端按域名分国内 / 海外两区）：

| 分组 | 平台 |
| --- | --- |
| 国内流媒体 | 网易云音乐、QQ音乐、酷狗音乐（推崇）、酷我音乐（推崇）、咪咕音乐、哔哩哔哩、汽水音乐、波点音乐、千千音乐、5SING 等 |
| 海外流媒体 | Spotify、Apple Music、YouTube、SoundCloud、TIDAL、Deezer、Qobuz、JOOX 等 |
| 电台 / 有声书 | 喜马拉雅、蜻蜓FM、荔枝FM、懒人听书、苹果播客 |
| 聚合 / 下载站 | GD音乐台、煎饼搜、MyFreeMP3、小白音乐、歌曲宝、下歌吧、米兔音乐 等 |

## 使用场景

- **界面适配**：显示分区把字号调到 85%~125%，字体默认内置 HarmonyOS Sans。
- **接入远端后端**：关于分区填远端 API 地址，本机不跑后端也能用。
- **扩展冷门音源**：导入自定义 .py/.js 脚本。

## 快速上手

### 导入自定义音源

「设置 → 自定义音源」支持两类脚本（运行时都在服务端）：

- **.py 插件**：继承 musicdl BaseMusicClient，导入即用，无额外环境要求。
- **.js 脚本（洛雪 user_api）**：由服务端 Node.js 子进程 worker 运行（段错误/OOM 隔离、可自动重启）；**PATH 上需有 `node`**，缺失时导入报明确提示。

导入方式：

```text
1. 本地导入：多选 .py/.js 进暂存区批量导入（同名自动 …_2 重命名）
2. 在线导入：粘贴脚本直链 URL，服务端拉取（绕开跨域）
3. 社区源：内置洛雪源仓库（默认 github.com/pdone/lx-music-source）自动同步，
   文件带 _repo_ 前缀；触发方式「启动时自动同步」(默认) /「仅手动」
4. 管理：启用 / 停用 / 改名 / 删除；下载可配代理池按序尝试
```

::: danger 执行风险
导入即在服务端以本机权限执行该脚本代码，请务必只导入可信来源。
:::

## 配置

| 设置 | 默认值 | 说明 |
| --- | --- | --- |
| 字号 | 100% | 85%~125% 滑杆实时生效，本机 |
| `search_size_per_source` | `5` | 每源搜索条数（1~50），服务端 |
| 测速范围 | domestic | 国内 / 海外 / 全部；服务端每 24h 自动测速 |
| 洛雪仓库自动同步 | 开 | `QSM_LX_REPO_AUTO_SYNC=0` 关闭 |
| 下载代理池 | 空 | 自定义源下载可按序尝试代理 |

完整清单见[配置项](/projects/qsm/reference/02-configuration.html)。

## 配置的三层落点与优先级

"改了设置不生效"多数是改错了层。QSM 配置分三处，各有写入方与生命周期：

| 层 | 存储 | 写入方 | 典型内容 | 生命周期 |
| --- | --- | --- | --- | --- |
| 本机偏好 | localStorage / `%LOCALAPPDATA%\qsm\` | 前端 / 壳 | 主题、字号、连播、歌词样式、API 地址 | 清缓存/重装客户端可能丢失 |
| 服务端配置 | `%ProgramData%\qsm\config.json` | `/api/settings` 部分更新 | 下载目录、测速范围、缓存参数、转码档案、搜索条数 | 随数据目录保留 |
| 环境变量 | 启动时进程环境 | 用户 / 服务定义 | `QSM_PROXY`、`BACKEND_PORT`、`QSM_DATA_DIR` | 改动需重启生效 |

优先级共同约定：**环境变量 > 代码常量**（如 `BACKEND_PORT` > `conn.SERVER_PORT`）；关闭类变量普遍接受 `0`/`false`/`off`/`no`。`/api/settings` 是部分更新——不传的字段保持原值，所以设置页分两次提交（改目录 / 改测速范围）不会互相清空。

## 自定义源的加载与刷新链

导入的源不是"放个文件就生效"，而是经过 loader 的计划计算与缓存失效链：

```text
导入 .py/.js → custom_sources/ 目录
   │
   ├─ .py：继承 musicdl BaseMusicClient，服务端直接加载
   └─ .js：Node.js 子进程 worker 运行（段错误/OOM 隔离、可自动重启）
         依赖 PATH 上有 node（缺失时导入报明确提示）
   │
   ▼
loader 计算「标签计划」(_label_plan)：
   用户命名 > 脚本头 @name > 文件名人话化
   │
   ▼
任一变更（导入/改名/启停/删除）→ 缓存失效
   │
   ▼
/api/sources 即时反映：
   labels        — 注册名 → 中文名（仅启用且加载成功）
   custom        — 全部自定义源注册名（含已禁用）
   custom_groups — 按脚本文件分组，搜索页渲染两层结构
```

判「是不是自定义源」只认 `custom` 表——已禁用源仍在 `custom` 里但从 `labels` 缺席，用 `labels` 的键判断会漏。社区源（`_repo_*.js`，默认仓库 `github.com/pdone/lx-music-source`）默认启动时自动同步，可用 `QSM_LX_REPO_AUTO_SYNC=0` 关掉改手动。

::: danger 自定义源即代码执行
导入即在服务端以本机权限运行脚本。洛雪 .js worker 的进程隔离只防崩溃，不防恶意代码读取本机资源。只导入可信来源。
:::

## 注意事项

- **本机 vs 服务端要分清**：本机偏好清缓存/重装客户端可能丢失，服务端配置随数据目录保留。
- **服务名默认不一致**：壳默认管理 `QsmServer`，musicdl-server 的 `install.bat` 注册的是 `QsmMusicDlServer`；复用已部署服务需设 `QSM_SERVER_SERVICE_NAME=QsmMusicDlServer`。
- **远端 API 时壳不探活**：壳的探活是明文 TCP（无 TLS），`https://` 远端直接放行主界面，连通性由前端 fetch 判断。
- 自定义源的信任边界见[安全与限制](/projects/qsm/reference/04-security-and-limits.html)。

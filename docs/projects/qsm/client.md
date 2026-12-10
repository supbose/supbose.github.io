---
layout: DocLayout
sidebar: false
title: '桌面客户端 (qsm)'
tagline: 'Tauri 2 壳 + Vue 3 前端：后端监管、搜索播放下载转码界面、随包 ffmpeg 本地转码'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
stack: 'Rust (Tauri 2) / Vue 3 / Vite 6'
---

## 介绍

桌面客户端仓库为 [cnb.cool/supbose/qsm](https://cnb.cool/supbose/qsm)，一个可独立构建单元内含两部分：

- **`src-tauri/`**：Rust 壳（crate `qsm-desktop-tauri`，单一二进制 `qsm.exe`，MSRV 1.77.2）。职责边界很克制——**只做连接与状态展示，不承载业务**：启动期更新检测 → 按「已注册服务 → nssm 注册服务 → 直接拉起 `qsm-server.exe` 进程」确保后端就绪 → `/api/health` 闸门放行主窗口；连不上则停在「无法连接后端」窗口（可重试、查服务状态、诊断/结束端口占用进程）。运行期每 5 秒探活后端、连续 3 次失败置「已断开」，但**绝不** kill 或重启后端
- **`frontend/`**：Vue 3 单页应用（hash 路由），两个构建入口——主界面 `index.html` 与独立视频播放器窗口 `player.html`。业务流量（REST + SSE）由前端 axios/fetch **直连后端**，不经 Rust 中转

三个窗口：`splash`（启动过渡）、`main`（1600×900 最小值）、`videoPlayer`。发布版本号唯一真源是**根 `package.json` 的 `version`**（当前 1.1.5），`tauri.conf.json` / `Cargo.toml` 是独立的内部编号。

## 核心特性

### 窗口与交互

<div class="ui-guide">
  <div class="ui-item">
    <strong>顶部标题栏</strong>
    <p>自定义标题栏（三窗口均 decorations:false）：应用名称、视频播放器按钮（打开独立播放窗口）、主题切换按钮（暗色 → 亮色 → 护眼三档循环，默认护眼，偏好存 localStorage）、窗口控制。</p>
  </div>
  <div class="ui-item">
    <strong>导航与状态</strong>
    <p>左侧主导航为「搜索」「转码管理」两个业务页（「歌单」入口已下线，路由保留）；左下角设置入口，旁边的后端状态点绿 = 已连接、红 = 未连接；底部常驻播放条。系统托盘支持最小化驻留，退出时显式摘除图标。</p>
  </div>
</div>

<div class="kbd-table-wrap">

| 快捷键 | 功能 | 说明 |
| --- | --- | --- |
| <kbd>空格</kbd> | 播放 / 暂停 | 焦点在输入框、下拉框、按钮或链接上时不触发，避免误操作 |
| <kbd>Alt</kbd> + <kbd>→</kbd> | 下一首 | 沿播放队列前进 |
| <kbd>Alt</kbd> + <kbd>←</kbd> | 上一首 | 队列开头时按钮置灰 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 选择联想词 | 搜索联想下拉中移动高亮项，回车直接搜索 |
| <kbd>Esc</kbd> | 关闭弹窗 / 抽屉 | 右键菜单、确认框均可收起 |

</div>

单实例应用（tauri-plugin-single-instance）：重复启动不新开窗口，而是还原/聚焦已有窗口并提示「客户端已经在运行中」。

### 搜索与下载

- **关键词**：输入时后端 `/api/search/suggest` 返回酷我联想词下拉（固定酷我源，失败静默返回空列表）
- **音质**：全部 / 最高 / 320k / 128k 四档（默认 128k）；服务端裁剪档位并校验实际码率，超限丢弃，无货时按 `128 → 320 → 最高` 阶梯降级重搜，结果带「已降级」标记
- **数据源**：推崇（酷狗 + 酷我）、默认、全选或逐个勾选；搜索页只展示测速达标（成功且延迟 < 30 秒）的源并按延迟排序；导入自定义源后出现「内置源 / 自定义源」双 tab
- **结果展示**：按源整批 / 边搜边显示（默认，服务端每 3 首攒一批推送）两种模式，在设置页切换
- **操作**：行内播放即点即放；勾选后「下载选中」批量下载；右键菜单支持下载、在文件夹中显示、复制链接、从结果移除等
- **下载管理**：播放条下载抽屉（下载中 / 已下载 / 失败记录）+ 独立下载页（状态汇总、完整路径、错误日志）；默认保存到 `%USERPROFILE%\Downloads\qsm-download`（路径由壳计算下发——服务端跑在 SYSTEM 账户下算不出正确用户目录），同名自动 `名称 (1).mp3` 递增

### 播放与歌词

- 播放条：上/下一首、缓冲转圈、进度拖动、悬停音量条；连播模式（列表循环 / 单曲循环 / 随机）记住在本机
- 歌词面板随进度高亮滚动、可点击跳转；样式逐行高亮 / 扫色跟唱
- 播放队列抽屉（双击切歌、悬停移除、清空不删文件）
- 播放缓存：播过的歌本机秒开；上限 MB（默认 500，0 = 不限）、有效期小时（默认 24，可 1~168）、随时手动清理——参数实际由服务端执行
- 播放模式：即点即放（默认，服务端 `.part` 半成品流式下发）/ 缓存后播放
- 视频播放窗口：独立入口 `player.html`，进度/倍速/全屏；`probe_video_codec` 探测编码，WebView2 解不了的（如 H.265）点「本地转码后播放」，由壳内 ffmpeg 转成 H.264 + AAC MP4，产物按「路径+大小+mtime」哈希缓存进 `%LOCALAPPDATA%\qsm\player-cache\`，可取消

### 转码管理

转码页登记文件（拖拽 / 粘贴路径 / 浏览），提交给服务端排队执行（并发上限、空闲续发）；行内播放成品、打开位置、删除/取消任务。「清空列表」只清显示登记，不删文件、不取消后台任务。

转换参数（与设置页「自动转码档案」共用，服务端校验白名单一致）：

| 目标 | 参数 | 可选值 |
| --- | --- | --- |
| 纯音频 | 音频编码 | 保持原始（copy，零损失最快）/ MP3 / AAC / FLAC / WAV |
| 纯音频 | 音频码率 | 128 / 192 / 256 / 320 Kbps（FLAC/WAV 无损不需要） |
| 视频 | 视频编码 | H264 / H265（本机播不了 H.265 时自动隐藏该选项） |
| 视频 | 视频码率 | 原始码率，或 256 ~ 20480 Kbps 共 11 档 |
| 视频 | 帧率 / 分辨率 | 帧率：原始或 12 ~ 60 fps；分辨率：原始 / 360p ~ 4K |
| 视频 | 音频编码 | 保持原始 / AAC / MP3 |

「设置 → 转码」开启自动转码后，下载完成的文件按参数档案自动转码；「强制转码」让同格式也重压；GPU 硬件编码（NVENC / QSV / AMF / VAAPI）自动探测、失败降级 CPU。

### 设置

左下角设置图标进入，九个分区。标注「本机」的偏好存 localStorage，其余写服务端 config.json：

| 分区 | 设置项 | 说明 |
| --- | --- | --- |
| 关于 | 版本与后端状态 | 应用版本（根 package.json）、musicdl 版本；绿/红点 |
| 关于 | API 地址 | 可填远端地址（如 `https://qsm.us.ci`）热切换，由壳落盘持久化；「恢复默认」回本机 |
| 关于 | 后端操作 | 启动 / 停止 / 重启内置后端；「安装服务」经 UAC 提权注册 Windows 服务 |
| 显示 | 字号 / 边框透明度 / 圆角 / 字体（本机） | 85%~125% 滑杆实时生效；字体默认内置 HarmonyOS Sans |
| 播放 | 播放模式 / 连播 / 歌词样式 / 缓存（本机） | 见「播放与歌词」 |
| 搜索 | 每源搜索条数 | 1 ~ 50，默认 5，存服务端 |
| 搜索 | 结果展示方式 / 面板默认展开 | 展示方式存服务端；面板展开为本机 |
| 转码 | 自动转码档案 | 开关、强制、GPU、输出目录、并行线程数 |
| 下载目录 | 保存位置 | 默认 `Downloads\qsm-download`，浏览 / 保存 / 恢复默认 |
| 数据源测速 | 测速范围与结果 | 国内 / 海外 / 全部；服务端每 24h 自动测速，可手动发起 |
| 自定义音源 | 导入与管理 | 见下节 |
| 提示 | 使用建议 | 使用建议与版权声明 |

### 自定义音源

「设置 → 自定义音源」扩展内置列表之外的音源，支持两类脚本（运行时都在服务端）：

- **.py 插件**：继承 musicdl BaseMusicClient，导入即用，无额外环境要求
- **.js 脚本（洛雪 user_api）**：由服务端 Node.js 子进程 worker 运行（段错误/OOM 隔离、可自动重启）；**PATH 上需有 node**，缺失时导入报明确提示

导入方式：本地多选 .py/.js 进暂存区批量导入（同名自动 `…_2` 重命名）；或粘贴脚本直链 URL 在线导入（服务端拉取，绕开跨域）。服务端内置洛雪源集合仓库（默认 `github.com/pdone/lx-music-source`）自动同步，文件带 `_repo_` 前缀；触发方式「启动时自动同步」（默认）/「仅手动」；下载可配代理池按序尝试。源管理支持启用 / 停用 / 改名 / 删除。

<Warning>导入即在服务端以本机权限执行该脚本代码，请务必只导入可信来源。</Warning>

### 数据源平台一览

接入 musicdl 生态的 60+ 音乐数据源（服务端按域名分国内 / 海外两区）：

| 分组 | 平台 |
| --- | --- |
| 国内流媒体 | 网易云音乐、QQ音乐、酷狗音乐（推崇）、酷我音乐（推崇）、咪咕音乐、哔哩哔哩、汽水音乐、波点音乐、千千音乐、5SING 等 |
| 海外流媒体 | Spotify、Apple Music、YouTube、SoundCloud、TIDAL、Deezer、Qobuz、JOOX 等 |
| 电台 / 有声书 | 喜马拉雅、蜻蜓FM、荔枝FM、懒人听书、苹果播客 |
| 聚合 / 下载站 | GD音乐台、煎饼搜、MyFreeMP3、小白音乐、歌曲宝、下歌吧、米兔音乐 等 |

## 使用场景

- **日常听歌下载**：装完即用，壳自动管后端，无需任何配置
- **纯界面复用远端后端**：设置页改 API 地址连远端部署的 musicdl-server（此时壳跳过本机探活与自启动，连通性由前端判断）
- **开发调试**：`npm run dev:tauri` 起桌面开发环境；`npm run dev:vite` 只调前端（Vite 代理 `/api` 到本机后端）

## 快速上手

### 环境要求

Windows 10/11 x64；Node.js（含 npm）、Rust 工具链 ≥ 1.77.2、Tauri 2 CLI（`cargo install tauri-cli`）、WebView2 Runtime；运行期还需后端可达（同目录 `qsm-server.exe`，或源码启动 musicdl-server，见[后端页](/projects/qsm/server.html)）。

### 构建运行（仓库根目录）

```bash
npm install                          # 安装前端依赖（frontend/ 下）
npm run dev:tauri                    # 桌面开发：清 5173 端口占用 → cargo tauri dev
npm run dev:vite                     # 仅前端开发（Vite 5173，/api 代理到后端）
npm run check:tauri                  # cargo check（Rust 壳快速校验）
npm run test:tauri                   # cargo test
npm run build                        # 前端构建 → frontend/dist
npm run clean:dist                   # node scripts/clean-dist.js（清理前端产物）
npm run build:tauri                  # 正式打包：自动先 clean-dist + 前端构建，再 cargo tauri build
```

安装包模板在 `inno-build/Main.iss`（通用 Inno Setup 6.7.3 模板，默认 x64；`EnableWebView2Check` 开关控制 WebView2 检测/打包）。`tauri.conf.json` 中 `bundle.active` 为 false——NSIS/MSI 直打包已停用，正式分发走 Inno Setup。

### 使用示例

第一次使用三步：**打开应用 → 搜索 → 播放或下载**。双击 `qsm.exe`，状态点变绿后在「搜索」页输入歌名（默认推崇源，结果逐个返回），点行内播放即试听；勾选后「下载选中」批量下载。建议先到「设置 → 数据源测速」跑一轮，搜索页会自动收敛到达标源。

## 配置

### 环境变量（Rust 壳读取）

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

### 本机文件位置

| 路径 | 内容 |
| --- | --- |
| `%LOCALAPPDATA%\qsm\backend-url.txt` | 设置页「API 地址」落盘（壳侧真源，供启动闸门与探活使用） |
| `%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log` | 壳日志（按日轮转，panic 也写这里） |
| `%LOCALAPPDATA%\qsm\player-cache\` | 播放器本地转码产物缓存 |
| localStorage（`qsm_theme` 等） | 主题、连播、歌词样式等「本机」偏好 |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsm/deps.html)。

## 注意事项

- **壳不承载业务、也不拥有后端**：退出应用不 kill 后端、不调 `/api/shutdown`；后端中途崩溃壳只监控不自动重启（悄悄换实例比崩溃更难排查），需用户在设置页手动重启
- **端口默认值三处对齐**：`src-tauri/src/config.rs`、`frontend/src/config.js`、服务端 `conn.py` 都是 52341，临时改端口请统一用 `BACKEND_PORT` 环境变量，不要改常量
- **`VITE_BACKEND_PORT` 只在 dev 生效**：生产端口唯一真源是壳经 `get_backend_info` 下发的 `base_url`，避免本机调试端口混进发布包
- **服务名默认不一致**：壳默认管理 `QsmServer`，而 musicdl-server 的 `install.bat` 注册的是 `QsmMusicDlServer`——复用已部署服务需设 `QSM_SERVER_SERVICE_NAME=QsmMusicDlServer`
- **CSP 与 asset 作用域收紧**：`script-src 'self'`；asset 协议默认只放开 `$DOWNLOAD/**`、`$HOME/**`，用户任意指定的下载/转码目录由前端经 `register_asset_dir` 运行时登记（拒绝相对路径与 `..`）
- **远端 API 地址时壳不探活**：壳的探活是明文 TCP（无 TLS），`https://` 远端直接放行主界面，连通性由前端 fetch 判断
- **release 为 GUI 子系统**：无控制台，panic 与后端启动失败只进 `%LOCALAPPDATA%\qsm\logs\`；反馈问题请附当日日志
- **`npm run dev:tauri` 前需退出生产版 qsm**：单实例机制会让 dev 启动秒退（脚本已内置检测提示）

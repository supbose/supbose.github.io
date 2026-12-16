---
layout: DocLayout
sidebar: false
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
title: 'qsPlayer 播放器'
tagline: '主播放器：播放、列表、快捷键、历史续播与工具箱，含验证与排障'
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 播放器（`src/main.rs`）是工具集的主窗口，负责本地音视频播放：无边框自绘窗口，支持打开文件对话框、命令行传参、窗口拖放三种入口。解码、音画同步、seek 与硬件解码全部交给 libmpv，画面经 mpv render API 直出 GPU 纹理，无 CPU 拷贝。本篇只讲这一篇就能把播放器用起来——日常操作、快捷键、历史续播、工具箱入口与排障。工具集全貌见[架构与工具集](/projects/qsplayer/dev/01-architecture.html)，全 exe 参数见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。

## 核心特性

- **无边框自绘窗口**：标题栏、空状态、控制条全部自绘（`src/kit/` 模板 + `src/ui.rs`），无第三方控件库。
- **播放列表四模式**：顺序 → 列表循环 → 单曲循环 → 随机；进度拖动、音量、倍速、全屏。
- **底部状态栏**：时长 / 分辨率 / 编码器 / 丢帧；音频文件用 symphonia 探测元数据并绘制频谱。
- **历史与收藏**：落 SQLite（`%APPDATA%\qsPlayer\qsplayer.db`）；侧栏「历史 / 收藏」面板用顶部 Tab 切「历史记录 / 我的收藏」，行尾星标切换收藏、删除按钮移除单行、标题行「清空」带二次确认；历史条显示「续播 至 mm:ss」，进度周期回写，点整行按书签位置继续播。
- **工具箱三入口**：剪裁 → [qsCut](/projects/qsplayer/guide/03-qscut.html)、转码 → [qsTranscode](/projects/qsplayer/guide/02-qstranscode.html)、加密 → [qsVaultList](/projects/qsplayer/guide/05-qsvaultlist.html)。冷启动外部窗口有 1.5s 节流窗口，避免「spawn 返回到子窗口标题可被枚举」的竞态导致连点开两个。
- **文件关联 + 单实例**：启动时先 `win::window_exists("音视频播放器")` 判定；窗口已开时把路径投进播放器专用收件箱 `NamedInbox("Player")` 并尽力置顶后直接退出，**绝不**用 `focus_window` 的返回值做判定（前台锁会静默失败导致误开新进程）；冷启动先 `clear()` 旧请求，避免刚开窗口就播到几小时前的文件。300ms 唤醒线程逐帧取件，第一批路径中第一路直接播放、其余入列表，不会「关联多个只播最后一个」。协议见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。
- **托盘自动拉起**：播放器启动即调用 `spawn_tray_process()` 拉起同目录 `qsTray.exe`；找不到时只打印 `[tray] 未找到同目录的 qsTray.exe，跳过托盘启动`，不影响播放。
- **窗口不可见自动暂停**：最小化或被其它窗口 100% 遮挡时视频自动暂停，重新可见自动续播；靠低频保活心跳检测遮挡状态。
- **画质保真**：mpv render API 只支持 OpenGL，禁用 wgpu、只用 glow，硬解零拷贝直送 UI。

## 使用场景

- **直接播放本地文件**：双击打开对话框、命令行传路径、或把文件拖进窗口。
- **连续追剧**：播放列表导入整个目录，开列表循环，关闭窗口后续播从历史恢复。
- **边看边转码 / 裁剪**：控制条「转码」按钮把当前播放文件带进 qsTranscode；工具箱「剪裁」拉起 qsCut。
- **播放加密视频**：工具箱「加密」入口打开 qsVaultList，`.qsv` 容器明文不落盘。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| 系统 | Windows 10+ x64 |
| 运行时 | 分发包内 `bin/` 需有 `libmpv-2.dll`、`vulkan-1.dll`、`d3dcompiler_47.dll`；`fonts/` 缺失会自动回退系统字体 |
| 字体 | 内置 HarmonyOS Sans SC 三字重（Regular / Medium / Bold），缺失逐字重回退客户端系统字体 |
| feature | 该 bin 需 `audio-meta`、`store-db`（见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)的 feature 门槛表） |

### 打开媒体

```bash
qsPlayer.exe "D:\Media\影片.mkv"   # 命令行直接打开；也可拖放文件到窗口
qsPlayer.exe --uitpl                 # UI 模版演示页（列表态）
qsPlayer.exe --uitpl-empty           # UI 模版演示页（空状态 / 拖拽区）
```

### 日常操作

1. 打开媒体后底部状态栏显示时长 / 分辨率 / 编码器；空格播放 / 暂停。
2. 拖动进度条跳转；方向键快退快进 5 秒；上下键调音量、M 静音。
3. 需要转码时点控制条「转码」，当前播放文件自动进 qsTranscode 列表（见[qsTranscode 转码](/projects/qsplayer/guide/02-qstranscode.html)）。
4. 关闭窗口后历史落 SQLite；再次打开同一文件可从历史「续播」。

### 快捷键

<div class="kbd-table-wrap">

| 快捷键 | 功能 |
| --- | --- |
| <kbd>Space</kbd> | 播放 / 暂停 |
| <kbd>←</kbd> / <kbd>→</kbd> | 快退 / 快进 5 秒 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 音量增 / 减 5 |
| <kbd>M</kbd> | 静音开关 |
| <kbd>F</kbd> | 全屏开关 |
| <kbd>Ctrl</kbd> + <kbd>O</kbd> | 打开文件 |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | 打开文件夹（导入全部媒体到列表） |
| <kbd>Esc</kbd> | 退出全屏 / 关闭弹窗 |

</div>

快捷键由 `src/main.rs` 的 `handle_keys()` 自绘处理，窗口获得焦点时生效；模态弹窗开启时媒体快捷键不穿透（仅 `Esc` 关闭最上层弹窗）。

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 画面正常 | 播放一段 H.264 视频 | 有画面，状态栏显示 `cuda[nv12]` 等硬解信息、无丢帧 |
| 声音正常 | 播放 AAC 音频 | AO 显示 wasapi、48kHz stereo |
| 续播生效 | 播放中途关窗后重开同文件 | 从上次位置继续 |
| 工具箱联动 | 播放中点「转码」 | qsTranscode 启动且列表含当前文件 |
| 历史续播 | 播到中段关窗，再从历史面板点同一文件 | 从记录的 `mm:ss` 起播，而不是从头 |
| 文件关联复用 | 窗口已开时双击关联文件 | 不新开进程，新文件在已有窗口播放 |
| 托盘自动拉起 | 启动播放器后看通知区 | 托盘图标出现；缺 `qsTray.exe` 时日志给出跳过原因 |

## 配置

播放器自身没有独立配置文件：跨应用共享设置（`qsCommon.prefs`）、SQLite 库位置与诊断环境变量见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。

## 播放引擎的分工

qsPlayer 自己不做解码 / 音画同步 / seek / 硬解——这些全交给 libmpv2，egui 只画窗口与控件：

```text
libmpv2 v7.0（不是停更的 libmpv）
  ├─ VO: gpu-next → mpv render API → GPU 纹理直出（cuda[nv12] 等硬解零拷贝）
  ├─ 解码 / 音画同步 / seek / 硬解全在这里
  └─ 画面不经过 CPU 拷贝到 egui
egui (eframe 0.37, 仅 glow)
  ├─ 窗口、控件、字幕叠加的 UI 层
  └─ 只把 mpv 的 GPU 纹理合成进帧
```

关键约束：`eframe` 必须 `default-features = false` + `features = ["glow"]`——mpv render API 只支持 OpenGL，开 wgpu 会破坏硬解零拷贝路径。这是 UI 层最不能动的一条。

## 快捷键的设计边界

快捷键不是全局热键，只在播放器窗口内生效，且遵循一条硬规则：**焦点在输入框、下拉框、按钮或链接上时不触发**。否则在搜索 / 改名时按空格会误触播放 / 暂停。

| 场景 | 可触发 | 不可触发（焦点在） |
| --- | --- | --- |
| 空格播放 / 暂停 | 媒体区、空白区 | 输入框、按钮、链接 |
| Alt+←/→ 切歌 | 任意非输入焦点 | 输入框内（避免打断输入） |
| 上下键选联想词 | 搜索联想下拉打开时 | 普通列表（交给列表自己处理） |

## 历史 / 收藏与续播面板

侧栏「历史 / 收藏」按钮与「播放列表」共用同一槽位，二者互斥显示：

| 操作 | 入口 | 结果 |
| --- | --- | --- |
| 打开历史面板 | 侧栏时钟图标按钮 | 顶部 Tab 默认「历史记录」，列出最近播放，每行显示文件名、时长与「续播 至 mm:ss」 |
| 切到收藏 | 面板顶部「我的收藏」Tab | 只显示点过星标的条目，收藏时若正在播放该文件，用实时进度而非列表快照做书签 |
| 续播 | 点历史 / 收藏行 | 把该行记录的 `position` 作为 mpv `loadfile` 的 `start` 选项**在加载前**传入；异步 loadfile 返回后再补 seek 会被丢弃，所以续播必须走这条路径 |
| 收藏 / 取消 | 行尾星标 | 切换收藏态并刷新缓存，收藏行记录当时的位置 |
| 删除 / 清空 | 行尾删除、标题行「清空」 | 单行移除或整表清空（二次确认）；清空按当前 Tab 分别作用于历史表 / 收藏表 |

进度按播放周期回写 SQLite，面板开着时缓存也会跟着刷新，所以「续播 至」不会停在打开面板那一刻；一次自然播完只衔接一次，连续播放列表末尾或重复同一文件时不会反复触发续播。

## 文件关联与托盘的进程边界

| 场景 | 触发 | 处理与验证 |
| --- | --- | --- |
| 关联文件但播放器已开 | 资源管理器双击 `.mkv` 等关联类型 | 第二个 `qsPlayer.exe` 通过 `window_exists` 判定后把路径投进 `NamedInbox("Player")`，置顶已有窗口后退出；验证：任务管理器里只有一个播放器进程，新文件开始播放 |
| 一次关联多个文件 | 选中多个文件一起「打开方式」 | 第一条播放，其余按投递顺序进播放列表并标脏缩略图；验证：播放列表出现全部文件 |
| 上次异常退出留下请求 | 冷启动 | 启动时 `player_inbox().clear()`；验证：不会突然播放几小时前投递的文件 |
| 启动播放器 | 正常双击 `qsPlayer.exe` | 自动拉起同目录 `qsTray.exe`；验证：通知区出现托盘图标，日志 `[tray] 托盘进程已启动` |
| 目录里没有 qsTray.exe | 开发期只编了播放器 | 静默跳过，日志说明原因；验证：播放器照常工作 |

::: tip 字体符号说明
内置 HarmonyOS Sans SC 缺 ✕ ✓ ▾ ▴ ▶ 等符号字形，UI 图标是**自绘**的，不是字体字符——看到方框说明字体文件缺失或被替换，见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)的 `fonts/` 布局。
:::

## 注意事项

::: tip 画质保真
mpv 的 render API 只支持 OpenGL，本项目禁用 wgpu、只用 glow，硬件解码零拷贝直接送进 UI。若同时启用 wgpu，画面要绕系统内存一圈，硬解零拷贝优势全部作废。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 程序双击无窗口直接退出 | `bin/vulkan-1.dll` 是否存在 | 缺它时延迟加载 libmpv 抛 `0xC06D007E`，无窗口无弹窗、stderr 为空 |
| 中文显示豆腐块 | `fonts/` 目录字体、是否为 woff2 | egui 0.37 只认 ttf/otf/ttc，woff2 被静默忽略；用 `woff2_to_ttf.py` 转换 |
| 播放失败但能启动 | 系统 UCRT | libmpv 依赖系统 UCRT，精简系统需先补 Windows Update |
| 关联文件开出两个播放器 | 窗口标题是否为「音视频播放器」 | 单实例靠 `window_exists` 判定，不能用置顶返回值；已有窗口时应投递后退出 |
| 续播没生效仍从头播 | 历史行是否有位置、`start` 是否在 loadfile 前设置 | 续播位置必须在 `loadfile` 之前作为 `start` 选项交给 mpv，事后 seek 会被异步加载丢弃 |
| 缩略图列表一直「生成中」 | 单张缩略图是否超过 15s | 超时会置取消位；后台线程没停则整只 Thumbnailer 退休重建，下次请求重新生成 |
| 看不到托盘图标 | 同目录是否有 `qsTray.exe`、是否已有托盘实例 | 播放器启动只尝试拉一次，缺失时日志说明；托盘本身有全局单实例互斥 |

跨 exe 的通用故障见[故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。

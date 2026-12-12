---
layout: DocLayout
sidebar: false
title: '架构与工具集'
tagline: '多 exe 分工、sibling 与收件箱协作、共享模块与设计边界'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv + ffmpeg'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 是一组 Windows 桌面工具：解码 / 音画同步 / seek / 硬件解码交给 libmpv，egui 只负责窗口与控件；各功能拆成独立 exe，靠同目录 sibling exe 与收件箱目录协作，不共享进程内存。本篇面向维护者讲清工具集分工、协作机制、共享模块与设计边界；**每个应用的用法与内部机制见「使用指南」下各自的单独篇章**。构建见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)。

> 本工具集按「每个应用单独一篇」组织：六个维护中的应用在 `guide/` 各占一篇完整专题，本篇只做跨应用的总览与协作机制，不重复各应用的细节。

## 核心特性

### 多可执行结构

| 可执行 | 入口 | 说明 | 应用篇 |
| --- | --- | --- | --- |
| `qsPlayer.exe` | `src/main.rs` | 播放器主窗口（需 `audio-meta`、`store-db` feature） | [qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) |
| `qsTranscode.exe` | `src/transcode.rs` | 转码压缩窗口，由控制条「转码」拉起（需 `store-db`） | [qsTranscode 转码](/projects/qsplayer/guide/02-qstranscode.html) |
| `qsCut.exe` | `src/cut.rs` | 视频剪裁窗口，五段布局 + 预览 + 区间导出（需 `store-db`） | [qsCut 裁剪](/projects/qsplayer/guide/03-qscut.html) |
| `qsVault.exe` | `src/vault.rs` | 加密容器（需 `vault-crypto`） | [qsVault 加密播放](/projects/qsplayer/guide/04-qsvault.html) |
| `qsVaultList.exe` | `src/vault_list.rs` | 批量加解密与密钥管理（需 `vault-crypto`） | [qsVaultList 批量加解密](/projects/qsplayer/guide/05-qsvaultlist.html) |
| `qsTray.exe` | `src/tray.rs` | 独立系统托盘进程，播放器关掉后托盘仍在（无 feature 门槛） | [qsTray 系统托盘](/projects/qsplayer/guide/06-qstray.html) |

`qsEdit`（`src/edit.rs`）与 `qsEditNew`（`src/edit_new.rs`）自 2026-11-12 起已搁置，仅留历史备份、源码零改动；剪辑 / 裁剪统一由 qsCut 接管，发版白名单不含这两个 exe。

### 协作机制

- **sibling exe**：转码 / 裁剪 / 加密窗口由播放器通过同目录 sibling exe 拉起，窗口单实例。
- **收件箱目录**：窗口已开时不新起进程，把请求文件写进 `%TEMP%/qs<名字>-inbox`（如 `qsTranscode-inbox`），目标窗口每 500ms 轮询取走。请求文件先写 `.tmp` 再 `rename` 成 `.txt`，只认 `.txt`，避免读半截。
- **双轨编码**：合法 UTF-8 路径原样写（新旧 exe 互读），非 UTF-8 写 `qsW8:` + 十六进制由取件端还原；无标记非 UTF-8 或脏 hex 一律丢弃，绝不喂给 `unsafe` 转换。冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，全过程不经 `to_string_lossy`。
- **窗口定位**：转码窗口启动用 Win32 `EnumWindows` 找播放器主窗口，右侧放不下放左侧、都放不下则 +48px 错位叠放，保证两窗边界可见；`QS_DEBUG_WIN=1` 输出枚举诊断。存在性判定（`window_exists`）与置顶（`focus_window`）分开，置顶失败不重复开进程。

### 共享模块

各 bin 以 `#[path]` 共享底层模块：`fonts` / `kit` / `shell` / `store` / `theme` / `ui` / `win` / `player`。公共窗口符号（默认尺寸、媒体扩展名、主题、缩放热区）收敛在 `src/shell.rs`。`src/kit/` 是四层 UI 模板（设计令牌 → 基础组件 → 页面模板 → 示例数据），业务侧只做数据映射；转码窗口已整体套用，转码参数 / Profile / 编码流程一行未动。

### 转码四态与进程挂起（摘要）

批量转换主按钮四态、进程级挂起 ffmpeg 子进程（`src/ffmpeg.rs` 的 `ProcGuard`）、`.part` 护栏——这是 qsTranscode 的内部机制，完整状态机与验证见[qsTranscode 转码](/projects/qsplayer/guide/02-qstranscode.html)。同理，qsCut 的区间语义见[qsCut 裁剪](/projects/qsplayer/guide/03-qscut.html)，qsVault 的加密数据链见[qsVault 加密播放](/projects/qsplayer/guide/04-qsvault.html)，qsVaultList 的令牌递送见[qsVaultList 批量加解密](/projects/qsplayer/guide/05-qsvaultlist.html)。本篇不重复这些细节。

## 技术栈

- 引擎：`libmpv2` v7.0（不是停更的 libmpv），render API 直出 GPU 纹理。
- GUI：`eframe` 0.37，必须 `default-features = false` + `features = ["glow"]`（mpv render API 只支持 OpenGL，不能开 wgpu）。
- 加密：`src/crypto.rs` / `dpapi.rs` / `vault_license.rs`，`.qsv` 容器 + `qsv://` 协议。
- 数据库：SQLite（`%APPDATA%\qsPlayer\qsplayer.db`）。
- 完整版本与协议见[依赖页](/projects/qsplayer/deps.html)。

## 跨进程协作的三种机制

六个 exe 不共享进程内存，靠三种机制协作，各有适用边界：

| 机制 | 用法 | 为什么不用别的 |
| --- | --- | --- |
| sibling exe 拉起 | 播放器从同目录起 `qsTranscode.exe` / `qsCut.exe` / `qsVault.exe`，窗口单实例 | 功能隔离，崩一个不影响播放器 |
| 收件箱轮询 | 窗口已开时不新起进程，写 `%TEMP%\qs<名>-inbox` 的 `.txt`，目标窗口 500ms 轮询 | eframe 不给业务层原始窗口消息，`WM_COPYDATA`/命名管道走不通；两端都不提权 |
| 一次性令牌通道 | qsVaultList 双击数据行播放时递凭据 | 免输直进，且**绝不触发加解密** |

窗口定位细节：转码窗口启动用 Win32 `EnumWindows` 找播放器主窗口，右侧放不下放左侧、都放不下 +48px 错位叠放，保证两窗边界可见。`QS_DEBUG_WIN=1` 输出枚举诊断。存在性判定（`window_exists`）与置顶（`focus_window`）分开——置顶失败不重复开进程。

## 共享模块与 feature 隔离

各 bin 用 `#[path]` 共享 `fonts` / `kit` / `shell` / `store` / `theme` / `ui` / `win` / `player`，公共窗口符号（默认尺寸、媒体扩展名、主题、缩放热区）收敛在 `src/shell.rs`。

`src/kit/` 是四层 UI 模板：**设计令牌 → 基础组件 → 页面模板 → 示例数据**，业务侧只做数据映射。转码窗口已整体套用，而转码参数/Profile/编码流程一行未动——这是"改 UI 不碰业务"的验证样本。验证入口是 `--uitpl` / `--uitpl-empty`。

## 搁置模块的边界

`qsEdit`（`src/edit.rs`）与 `qsEditNew`（`src/edit_new.rs`）自 2026-11-12 起搁置：仅留历史备份、**源码零改动**，剪辑/裁剪统一由 qsCut 接管，发版白名单不含这两个 exe。维护时不要"顺手修"它们——任何改动都会打破"历史备份零改动"的约定。

## 注意事项

::: tip 关键设计
UI 层禁用 wgpu 只用 glow，保住硬解零拷贝；跨进程协作不靠 `WM_COPYDATA`/命名管道（eframe 不给业务层原始窗口消息），改用临时目录轮询，两端都不需要提权。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 改 UI 模板 | 改 `src/kit/` 四层，业务只做数据映射；验证 `--uitpl` / `--uitpl-empty` |
| 加收件箱类型 | 复用 `src/shell.rs` 的 `.tmp`→`.txt` 与双轨编码实现，勿另写 |
| 改转码流程 | 保留四态与 `ProcGuard` 挂起语义、`.part` 护栏 |

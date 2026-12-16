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
| `qsTray.exe` | `src/tray.rs` | 独立系统托盘进程，播放器启动时自动拉起、关掉播放器后仍在（无 feature 门槛） | [qsTray 系统托盘](/projects/qsplayer/guide/06-qstray.html) |

`qsEdit`（`src/edit.rs`）与 `qsEditNew`（`src/edit_new.rs`）自 2026-11-12 起已搁置，仅留历史备份、源码零改动；剪辑 / 裁剪统一由 qsCut 接管，发版白名单不含这两个 exe。

### 协作机制

- **sibling exe**：转码 / 裁剪 / 加密窗口由播放器通过同目录 sibling exe 拉起，窗口单实例。
- **收件箱目录**：窗口已开时不新起进程，把请求文件写进 `%TEMP%/qs<名字>-inbox`（如 `qsTranscode-inbox`），目标窗口每 500ms 轮询取走。请求文件先写 `.tmp` 再 `rename` 成 `.txt`，只认 `.txt`，避免读半截。
- **双轨编码**：合法 UTF-8 路径原样写（新旧 exe 互读），非 UTF-8 写 `qsW8:` + 十六进制由取件端还原；无标记非 UTF-8 或脏 hex 一律丢弃，绝不喂给 `unsafe` 转换。冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，全过程不经 `to_string_lossy`。
- **窗口定位**：转码窗口启动用 Win32 `EnumWindows` 找播放器主窗口，右侧放不下放左侧、都放不下则 +48px 错位叠放，保证两窗边界可见；`QS_DEBUG_WIN=1` 输出枚举诊断。存在性判定（`window_exists`）与置顶（`focus_window`）分开，置顶失败不重复开进程。
- **播放器单实例 + 专用收件箱**：`src/main.rs` 启动时先 `window_exists("音视频播放器")`；已开则把命令行路径投进 `NamedInbox("Player")` 并尽力置顶后退出，冷启动先 `clear()` 旧请求。300ms 唤醒线程逐帧取件，第一路播放、其余入列表。绝不能用 `focus_window` 返回值当复用判定（前台锁会静默失败）。
- **凭据缓存跨进程锁**：`src/vault_license.rs` 用 `Global\qsVaultLicenseCacheLock` / `Global\qsVaultTotpCacheLock` 命名互斥体串行化「读盘 → 合并 → 回写」；临时文件 `<缓存>.<pid>.part` 避免两 exe 互踩；损坏文件改名 `.corrupt-*-<纳秒>` 隔离而不是删除；`WAIT_ABANDONED` 可接管持锁进程崩溃的情况，10s 超时退化为无锁写。
- **剪贴板定时清除**：`shell::CLIPBOARD_SECRET_TTL = 60s`，两个加密应用的敏感串复制共用；到点写空串覆盖，本应用内再次复制则取消本次清除。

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

## 稳定性修复映射（v1.2.16 / v1.2.17）

维护时按「症状 → 源码位置」定位，不要绕过这些护栏：

| 编号 | 问题 | 修复位置与机制 | 相关应用篇 |
| --- | --- | --- | --- |
| P0-1 | keyed MAC 校验失败时明文 `.part` 残留 | `src/crypto.rs::check_keyed_mac()` 把 IO 错误与 MAC 不一致统一收口为 `drop(out)` + 删 `.part`；老文件仍返回原摘要 `integrity`，兼容口径不变 | [qsVault](/projects/qsplayer/guide/04-qsvault.html) |
| P0-2 | 进程级暂停的 PID 复用 / 部分成功 / 挂起期崩溃 | `src/ffmpeg.rs::ProcGuard` 持句柄 + 创建时间校验，全部线程成功才生效、失败回滚，`resume()` 重试 3 次，挂起期每轮 `try_wait()`，停止走 5s 有界等待 | [qsTranscode](/projects/qsplayer/guide/02-qstranscode.html) |
| P1-1 | 播放器无自身单实例，文件关联开出多个窗口 | `src/main.rs::window_exists` + `NamedInbox("Player")` + 300ms 唤醒线程 + 冷启动清旧请求 | [qsPlayer](/projects/qsplayer/guide/01-qsplayer.html) |
| P1-2 | 缩略图 15s 超时不取消旧线程 | `src/player.rs::ThumbTask { path, started, cancel, handle }`，超时置取消位，`is_finished()` 为假则 `retired` 并重建 Thumbnailer | [qsPlayer](/projects/qsplayer/guide/01-qsplayer.html) |
| P1-3 | 许可证 / TOTP 缓存跨进程同名 `.part`、非原子合并 | `src/vault_license.rs` 命名互斥体 + `<pid>.part` + 损坏隔离 | [qsVaultList](/projects/qsplayer/guide/05-qsvaultlist.html) |
| P1-4 | `.part` 5s mtime 护栏与暂停冻结冲突、进度消息突发 | `src/shell.rs::part_is_held()` 用 Windows `rename(p,p)` 自改名探测持有者；恢复时丢弃积压进度并重置 `last_msg`；`ERR_CANCELLED` 统一取消语义 | [qsTranscode](/projects/qsplayer/guide/02-qstranscode.html) |
| P1-5 | qsCut 看门狗超时误报 Canceled、panic 后监视线程长活 | `src/cut_export.rs` 独立 `timed_out` 优先归类为「导出超时」，RAII `FinishGuard` 保证 panic 也置 `finished`，EOF 预算最长 1800s | [qsCut](/projects/qsplayer/guide/03-qscut.html) |
| P1-6/7 | README / 官网口径漂移、包内 exe 清单手写 | README 拖放与暂停四态口径刷新、site 版本更新、打包脚本 `README.txt` 由 `EXE_FILES` 动态生成，`package.json` 删废弃脚本入口 | [构建与打包](/projects/qsplayer/deploy/01-build-and-package.html) |
| v1.2.17 | qsVaultList 设置页补 TOTP 续期 | `src/vault_list.rs::renew_selected_totp_with(persist)`，独立续期码字段 + 共用冷却 + merged 写盘 + 按 ID 复位选中；5 条回归测试 | [qsVaultList](/projects/qsplayer/guide/05-qsvaultlist.html) |

## 仓库内的两个「非 Rust」部分

- `src/kit/`：egui 自绘 UI 模板（设计令牌 → 基础组件 → 页面模板 → 示例数据），`--uitpl` / `--uitpl-empty` 是验证入口。
- `site/`：面向终端用户的静态说明网站（原生 HTML / CSS / JS），版本与下载地址由 `site/site.config.json` 注入；`scripts/build_demo_web.sh` / `setup_web.sh` 是 wasm 模板残留、已废弃，不要当成官网构建脚本。详见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)。

## 测试基线

源码仓库的权威口径是串行运行 `cargo test --bins -- --test-threads=1` → **1219 passed / 1 ignored / 0 failed**（qsVaultList 178 条，含 5 条续期回归）。默认并发时 qsEdit 的 `encode_paused_freezes_child_then_resumes` 与 qsCut 的「自定义输出目录的陈旧残片被清扫且活跃残片保留」偶发时序失败，单独重跑均通过，与本功能无关。

## 注意事项

::: tip 关键设计
UI 层禁用 wgpu 只用 glow，保住硬解零拷贝；跨进程协作不靠 `WM_COPYDATA`/命名管道（eframe 不给业务层原始窗口消息），改用临时目录轮询，两端都不需要提权。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 改 UI 模板 | 改 `src/kit/` 四层，业务只做数据映射；验证 `--uitpl` / `--uitpl-empty` |
| 加收件箱类型 | 复用 `src/shell.rs` 的 `.tmp`→`.txt` 与双轨编码实现，勿另写 |
| 改转码流程 | 保留四态与 `ProcGuard` 挂起语义、`.part` 护栏，取消判定统一用 `ffmpeg::ERR_CANCELLED` |
| 改加密 / 缓存流程 | `check_keyed_mac` 的失败收口必须删 `.part`；写缓存必须持命名互斥体并用 `<pid>.part`；损坏文件隔离不删除 |
| 改播放器启动 | 不能用 `focus_window` 返回值判单实例；冷启动先清 `NamedInbox("Player")`；续播位置必须在 `loadfile` 前作为 `start` 传入 |
| 改 TOTP 入口 | 所有验码入口共用 `code_cooling()` 5 次 / 30 秒；码提交前后 `zeroize()`；成功写盘用 `save_totp_caches_merged()`，按 `license_id` 复位选中 |

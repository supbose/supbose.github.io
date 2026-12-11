---
layout: DocLayout
sidebar: false
title: '转码、裁剪与加密'
tagline: 'qsTranscode/qsCut/qsVault 三工具的用法、四态按钮、收件箱协作与加密边界'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv + ffmpeg'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 把功能拆成多个独立 exe，彼此靠同目录 sibling exe 与收件箱目录协作，不共享进程内存。本篇讲三个常用工具：转码（qsTranscode）、裁剪（qsCut）、加密播放（qsVault），以及它们之间的协作机制与加密威胁边界。工具集全貌见[架构与工具集](/projects/qsplayer/dev/01-architecture.html)。

## 核心特性

- **qsTranscode（转码压缩）**：五档参数档案 + ffmpeg 编码，主按钮四态（全部转换 → 全部暂停 → 继续转码 → 停止中…）；暂停是进程级挂起 ffmpeg 子进程，`.part` 保留，恢复后继续写同一文件。
- **qsCut（视频裁剪）**：五段布局 + 真实预览 + 区间导出，输出格式复用 qsTranscode 参数档案。
- **qsVault（加密播放）**：把媒体加密成 `.qsv` 容器，解锁后经 `qsv://` 协议交给 libmpv 播放，明文不落盘；口令只在窗口输入，绝不进 argv，用完 `zeroize`。
- **收件箱协作**：转码窗口已开时，播放器把文件写进 `%TEMP%/qsTranscode-inbox` 请求文件，转码窗口每 500ms 轮询取走；请求文件先写 `.tmp` 再 rename 成 `.txt`，避免读到半截。
- **非 UTF-8 路径安全**：请求内容双轨编码——合法 UTF-8 原样写，非 UTF-8 写 `qsW8:` + 十六进制由取件端无损还原；全程不经过 `to_string_lossy`。

## 使用场景

- **压缩视频**：控制条「转码」把当前播放文件带进 qsTranscode，选档案后批量转换。
- **截取片段**：工具箱「剪裁」或转码列表「视频裁剪」把文件交给 qsCut 做区间导出。
- **保护隐私视频**：qsVault 加密成 `.qsv`，配许可证 / TOTP 二因子，明文不落盘。
- **多进程联动**：播放器、转码窗口同时开着，新文件自动入列、窗口置前，不重复开进程。

## 快速上手

### 转码

```bash
qsTranscode.exe --add="D:\Media\a.mp4"     # 冷启动并加入待转列表（--add 可重复传）
qsTranscode.exe --demo --params            # 示例数据 + 启动即展开参数面板
```

从播放器控制条点「转码」时：

| 情形 | 行为 |
| --- | --- |
| 转码窗口未开 | 拉起 qsTranscode.exe，用 `--add=<路径>` 把当前播放文件带过去，启动即在列表里 |
| 转码窗口已开 | 不新起进程：把文件写进收件箱目录，转码窗口轮询取走并入列，同时把窗口移到前台 |

窗口单实例，连点不会开出第二个。窗口存在性判定与置顶分开——置顶可能被系统前台锁拒绝，不能因置顶失败就又开一个进程。

### 裁剪

```bash
qsCut.exe --add="D:\Media\a.mp4"           # 冷启动剪裁窗口并带入文件
```

播放器「工具箱 → 剪裁」、转码列表「视频裁剪」按钮都通过 `--add=<路径>` 把文件交给它编辑裁剪。

### 加密播放

```bash
qsVault.exe --add="D:\Media\a.qsv"         # 打开加密文件（口令只在窗口输入，不进 argv）
```

加密流程：qsVault 把媒体加密成 `.qsv` 容器 → 解锁后经 `qsv://` 自定义协议交给 libmpv 播放 → 明文不落盘。许可证 / TOTP 二因子在 `src/vault_license.rs`，凭据保护走 DPAPI（`src/dpapi.rs`）。格式规范与验证链见项目仓库的 qsVault 开发文档。

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 转码四态 | 点主按钮依次观察 | 空闲→运行中→暂停中→停止中，文案与禁用状态正确 |
| 暂停不卡死 | 暂停转码等待超过看门狗阈值 | 进程挂起期间看门狗计时冻结，不会被误判卡死；恢复后继续写同一 `.part` |
| 收件箱入列 | 转码窗口已开时从播放器点转码 | 文件进列表、窗口置前，不新起进程 |
| 加密播放 | 加密一段视频后解锁播放 | 明文不落盘，`.qsv` 用 ffprobe 看不到内容 |

## 配置

- 转码参数档案与历史：SQLite `%APPDATA%\qsPlayer\qsplayer.db`（与播放器、qsCut 共用）。
- 转码输出格式见仓库 README「转码输出格式」章节与 `src/encode_format.rs`。
- 诊断环境变量 `QS_DEBUG_WIN=1` 输出转码窗口枚举日志。

## 转码四态与进程挂起

批量转换主按钮是个四态状态机，不是简单的"开始/停止"：

```
空闲「全部转换」
   │ 点击
   ▼
运行中「全部暂停」  ──点击──▶ 暂停中「继续转码」
   │                                  │ 点击
   │ 请求停止                          └──▶ 回到运行中
   ▼
停止中…（禁用防重复点击）→ 空闲
```

**暂停是进程级挂起**，不是"停止再重来"：`src/ffmpeg.rs` 的 `ProcGuard` 在 Windows 上枚举 ffmpeg 线程调 `SuspendThread`/`ResumeThread`——写入冻结、`.part` 保留、看门狗计时一并冻结。继续时从冻结点接着写，不重头转。

护栏：进程启动时会清扫遗留 `.part`，但遇到"仍被持有"（上次的 ffmpeg 还活着）则跳过，不硬删——避免两个进程同时写同一个半成品。

## 裁剪的区间语义

qsCut 接管了原 qsEdit 的剪辑/裁剪职责（qsEdit/qsEditNew 自 2026-11-12 起搁置，源码零改动、发版白名单不含）。裁剪的五段布局：预览 + 入点/出点 + 时长 + 导出格式 + 任务。区间以毫秒级精度处理，导出时按选中的入出点切片，不改动源文件。

## 加密播放的数据链

```
.qsv 文件（密文容器）
   │
   ├─ 解锁：Argon2id 派生密钥 → ChaCha20 流解密
   │         明文不落盘
   ▼
qsv:// 自定义协议 → libmpv 流式解密播放
   │
   └─ 一次性令牌通道递送凭据（qsVaultList 双击数据行时）
       └─ 免输直进，绝不触发加解密
```

加密细节与保护边界见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。

## 注意事项

::: warning 加密威胁模型（如实口径）
`.qsv` 能挡住第三方播放器 / ffprobe / 文本编辑器直接看内容，但**不能**防御能注入本应用到系统的恶意软件、内存抓取、屏幕录制等。详细边界见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。
:::

::: tip 暂停 ≠ 中止
转码「暂停」是进程级挂起 ffmpeg 子进程、写入冻结、`.part` 保留；要彻底结束请点运行状态行的「停止」。进程启动清扫 `.part` 时有「仍被持有则跳过」护栏，另一实例暂停转码不会被误删。
:::

`qsEdit` / `qsEditNew` 自 2026-11-12 起已搁置（仅留历史备份、源码零改动），剪辑 / 裁剪统一由 qsCut 接管。

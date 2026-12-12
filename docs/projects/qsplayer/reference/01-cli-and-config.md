---
layout: DocLayout
sidebar: false
title: '命令行与配置'
tagline: '各 exe 参数、快捷键表、共享配置与环境变量'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 工具集通过命令行参数与收件箱目录协作。本文汇总各 exe 的参数、共享配置与诊断环境变量。

## 核心特性

- **冷启动投递**：`--add=<路径>` 可重复传入多个媒体文件；播放器支持命令行打开与拖放两种入口，`qsVault.exe` 的加密口令只在窗口输入、不进 argv。
- **参数即入口**：`--uitpl` / `--uitpl-empty` 打开 UI 模板演示页，`--demo --params` 以示例数据启动并展开参数面板，便于验证 UI 改动。
- **配置三处落点**：各 bin 共享 `qsCommon.prefs`；参数档案与历史固定在 `%APPDATA%\qsPlayer\qsplayer.db`；跨进程请求落在 `%TEMP%\qs*-inbox`。
- **收件箱双轨编码**：请求文件先写 `.tmp` 再 rename 成 `.txt`；非 UTF-8 路径用 `qsW8:` + 十六进制无损传递，接收端还原。
- **诊断与运行库**：`QS_DEBUG_WIN=1` 输出窗口枚举日志；`.cargo/config.toml` 开启静态 CRT（`-C target-feature=+crt-static`），不依赖目标机 VC++ 运行库。

## 各 exe 使用示例

```bash
qsPlayer.exe "D:\Media\影片.mkv"            # 命令行直接打开；也可拖放文件到窗口
qsPlayer.exe --uitpl                        # UI 模版演示页（列表态）；--uitpl-empty 为空状态
qsTranscode.exe --add="D:\Media\a.mp4"      # 冷启动并加入待转列表（可重复传）
qsTranscode.exe --demo --params             # 示例数据 + 启动即展开参数面板
qsCut.exe --add="D:\Media\a.mp4"            # 冷启动剪裁窗口并带入文件
qsVault.exe --add="D:\Media\a.qsv"          # 打开加密文件（口令只在窗口输入，不进 argv）
qsTray.exe                                  # 常驻托盘，双击拉起播放器
npm run package                             # 按白名单出分发包
```

## 配置

- **跨应用共享设置**：`qsCommon.prefs` 一份文件被各 bin 挂载，主题 / 认证默认项保证多窗口外观一致
- **参数档案与历史**：SQLite 库固定在 `%APPDATA%\qsPlayer\qsplayer.db`（qsPlayer 历史/收藏、qsTranscode/qsCut 档案共用）
- **收件箱目录**：`%TEMP%\qsTranscode-inbox`、`%TEMP%\qs<名字>-inbox`；请求文件先写 `.tmp` 再 rename 成 `.txt`，非 UTF-8 路径用 `qsW8:` + 十六进制双轨编码无损传递
- **诊断环境变量**：`QS_DEBUG_WIN=1` 输出转码窗口定位的窗口枚举日志
- **静态 CRT**：`.cargo/config.toml` 开 `-C target-feature=+crt-static`

## 快捷键

<div class="kbd-table-wrap">

| 快捷键 | 功能 |
| --- | --- |
| <kbd>Space</kbd> | 播放 / 暂停 |
| <kbd>←</kbd> / <kbd>→</kbd> | 快退 / 快进 5 秒 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 音量增 / 减 5 |
| <kbd>M</kbd> | 静音开关 |
| <kbd>F</kbd> | 全屏开关 |

</div>

## 各 exe 的 feature 门槛

同一个 workspace 里多个 bin，各自需要不同 feature 才能编译——直接从源码 `[[bin]]` 的 `required-features` 来的：

| exe | 必需的 feature | 缺 feature 时 |
| --- | --- | --- |
| `qsPlayer.exe` | `audio-meta`、`store-db` | 该 bin 不参与构建 |
| `qsTranscode.exe` | `store-db` | 同上 |
| `qsCut.exe` | `store-db` | 同上 |
| `qsVault.exe` / `qsVaultList.exe` | `vault-crypto` | 同上 |
| `qsTray.exe` | 无（基础构建即有） | — |

`--uitpl` / `--uitpl-empty` 是 UI 模板预览参数（验证 `src/kit/` 四层模板用），`--preview --stage` 系列在 launcher 项目里；不要混用。

## 收件箱的路径编码（双轨）

跨进程递文件路径不用 `WM_COPYDATA`/命名管道（eframe 不给业务层原始窗口消息），改用 `%TEMP%\qs<名字>-inbox` 目录轮询。请求文件先写 `.tmp` 再 `rename` 成 `.txt`，取件端每 500ms 只认 `.txt`——避免读到写一半的内容。

文件内容（单行路径）采用**双轨编码**，这是处理 Windows 非 UTF-8 路径的关键：

| 路径类型 | 写入 | 取件端 |
| --- | --- | --- |
| 合法 UTF-8 | 原样写 | 原样读，字节与旧版完全一致（新旧 exe 互读） |
| 含孤立代理项等非 UTF-8 | `qsW8:` + 十六进制字节 | 按 hex 无损还原 |
| 无标记且非 UTF-8 / 脏 hex | — | **丢弃**，绝不喂给 `unsafe` 转换 |

冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，全过程不经过 `to_string_lossy`——非 UTF-8 路径不会被 U+FFFD 改写。这是"文件名乱码还能正常播"的底层保障。

## 注意事项

::: tip 口令不进 argv
`qsVault` 的口令只在窗口输入，绝不进 argv / 收件箱 / 环境变量，用完立即 `zeroize`。
:::

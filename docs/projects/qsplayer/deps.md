---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: '音视频播放器 第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
---

本页清单逐库核实：版本逐字取自 `Cargo.lock`；协议为 SPDX 标识，双许可写作 `MIT OR Apache-2.0`；本地/路径依赖单独标注。

## 直接依赖（`Cargo.toml`，版本以 `Cargo.lock` 为准）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| eframe | 0.37.0 | MIT OR Apache-2.0 | GUI 框架。`default-features = false`，启用 `default_fonts` / `glow` / `accesskit` / `clipboard` / `wayland` / `x11` / `web_screen_reader`；禁用 wgpu 保零拷贝 |
| libmpv2 | 7.0.0 | LGPL-2.1-or-later | mpv 播放 / 编码引擎绑定（qsPlayer / qsTranscode / qsCut / qsVault） |
| rfd | 0.15.4 | MIT | 原生文件 / 目录选择对话框 |
| windows-sys | 0.61.2 | MIT OR Apache-2.0 | 裸 Win32 托盘，**仅 qsTray 使用**（feature 只开 Shell / 窗口消息子集） |
| rusqlite | 0.41.1 | MIT | SQLite（`bundled`）。optional，feature `store-db`：qsPlayer / qsTranscode / qsCut |
| symphonia | 0.6.1 | MPL-2.0 | 音频元数据探测（mp3/flac/wav/aac/ogg/vorbis）。optional，feature `audio-meta`：仅 qsPlayer |
| chacha20 | 0.10.2 | MIT OR Apache-2.0 | 流加密。optional，feature `vault-crypto`：仅 qsVault / qsVaultList |
| argon2 | 0.6.0 | MIT OR Apache-2.0 | 口令派生（内存硬化）。`default-features = false`，同上 |
| sha2 | 0.11.1 | MIT OR Apache-2.0 | 旧文件摘要兼容，同上 |
| blake3 | 1.8.7 | CC0-1.0 OR Apache-2.0 OR Apache-2.0 WITH LLVM-exception | 新文件内容摘要（BLAKE3-256），同上 |
| zeroize | 1.9.1 | MIT OR Apache-2.0 | 口令 / 密钥内存清零，同上 |
| getrandom | 0.4.3 | MIT OR Apache-2.0 | 随机数，同上 |
| qrcodegen | 1.8.0 | MIT | 许可证二维码绘制，同上 |
| hmac | 0.13.0 | MIT OR Apache-2.0 | keyed_mac 头校验，同上 |
| sha1 | 0.11.0 | MIT OR Apache-2.0 | 许可证协议摘要，同上 |

**feature ↔ bin 映射**（`required-features` 保证被 gate 的模块只在对应 feature 开启时参与编译）：

| feature | 启用依赖 | 需要的 bin |
| --- | --- | --- |
| `audio-meta` | symphonia | qsPlayer |
| `store-db` | rusqlite | qsPlayer、qsTranscode、qsCut |
| `vault-crypto` | chacha20 / argon2 / sha2 / blake3 / zeroize / getrandom / qrcodegen / hmac / sha1 | qsVault、qsVaultList |
| （无 feature） | — | qsTray（仅 windows-sys）、qsEdit / qsEditNew（已搁置） |

直接依赖表里的版本是本 crate 实际选用的那一版；`Cargo.lock` 中另有同名库的其他版本，属于传递依赖、不是本项目的直接约束：

| 库 | 锁文件中的全部版本 | 本项目直接选用 | 说明 |
| --- | --- | --- | --- |
| `getrandom` | `0.3.4` / `0.4.3` | `0.4.3` | 版本声明来自 `Cargo.toml` 的 `0.4.3`；`0.3.4` 由其他依赖树引入 |
| `windows-sys` | `0.52.0` / `0.59.0` / `0.61.2` | `0.61.2` | 本 crate 仅托盘使用 `windows-sys 0.61`，只开 `Win32_Foundation` / `Win32_UI_Shell` / `Win32_UI_WindowsAndMessaging` 三个 feature；其余两版来自传递依赖 |

> `src/kit/` 与 `site/` 都是仓库内代码 / 静态页面，没有独立清单，不引入新的直接依赖；`site/` 只使用原生 HTML / CSS / JavaScript。

## 关键传递依赖（`cargo tree -e normal`，版本取 `Cargo.lock`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| egui / egui-winit | 0.37.0 / 0.37.0 | MIT OR Apache-2.0 | eframe 的即时模式 UI 核心与 winit 后端 |
| winit | 0.30.13 | Apache-2.0 | 窗口与输入事件 |
| glutin / glutin-winit | 0.32.3 / 0.5.0 | Apache-2.0 / MIT | OpenGL 上下文（glow 渲染路径） |
| accesskit | 0.25.2 | MIT OR Apache-2.0 | 无障碍支持 |
| arboard / clipboard-win | 3.7.0 / 5.4.1 | MIT OR Apache-2.0 / BSL-1.0 | 系统剪贴板（`clipboard` feature，序列号 / 口令复制） |
| libmpv2-sys | 4.0.1 | LGPL-2.1-or-later | libmpv2 的 FFI 层，链接期 `rustc-link-lib=mpv`（需 `lib/mpv.lib`） |
| libsqlite3-sys / hashlink / fallible-iterator | 0.39.1 / 0.12.2 / 0.3.0 | MIT / MIT OR Apache-2.0 / MIT OR Apache-2.0 | rusqlite `bundled` 的 SQLite 编译与辅助层 |
| cipher / blake2 / base64ct | 0.5.2 / 0.11.0 / 1.8.3 | MIT OR Apache-2.0 | chacha20 / argon2 的底层组件 |

> 本项目无本地/路径依赖，全部来自 crates.io。

::: tip mpv 运行时许可合规
`libmpv2` / `libmpv2-sys` 绑定 crate 本身为 LGPL-2.1-or-later，但运行时链接的 **mpv 主体为 GPL-2.0-or-later**（可用 `-Dgpl=false` 降级为 LGPL-2.1-or-later，但会失去部分功能），其静态打包的 FFmpeg 为 LGPL-2.1-or-later，全功能构建常启用 GPL 组件（x264 GPL-2.0+、x265 GPL-3.0+ 等）。随包分发的 `libmpv-2.dll` 实际整体落在 **GPL** 传染范围内，闭源分发前需评估 mpv / FFmpeg 对应源码的提供义务。
:::

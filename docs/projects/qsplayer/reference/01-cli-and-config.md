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
- **配置三处落点**：各 bin 共享 `qsCommon.prefs`；参数档案与历史固定在 `%APPDATA%\qsPlayer\qsplayer.db`；跨进程请求落在 `%TEMP%\qs*-inbox`。播放器另有 `NamedInbox("Player")` 专门接文件关联投递。
- **收件箱双轨编码**：请求文件先写 `.tmp` 再 rename 成 `.txt`；非 UTF-8 路径用 `qsW8:` + 十六进制无损传递，接收端还原。
- **诊断与运行库**：`QS_DEBUG_WIN=1` 输出窗口枚举日志；`.cargo/config.toml` 开启静态 CRT（`-C target-feature=+crt-static`），不依赖目标机 VC++ 运行库。
- **输出格式单一数据源**：`src/encode_format.rs` 同时供 qsTranscode 与 qsCut 使用，视频 5 种 / 纯音频 6 种，封装器、编码器、后缀与禁用原因都在表里，见下方总表。
- **使用说明网站**：仓库 `site/` 下的静态页面（原生 HTML/CSS/JS），版本号与下载地址由 `site/site.config.json` 动态注入；源码里该配置当前写 `v1.2.15`，与 `package.json` 的 `1.2.17` 独立维护。
- **凭据保护常量**：`shell::CLIPBOARD_SECRET_TTL = 60s`，敏感串复制后自动清空；许可证 / TOTP 缓存写盘有全局命名互斥体与 `<pid>.part` 隔离。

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

## 输出格式总表（`src/encode_format.rs`）

选中项同时决定封装器（`of=`）、编码器与后缀；下标越界时分别回退 MP4 / MP3。禁用组合在下拉里置灰并写明原因，编码前还有一次兼容性预检。

### 视频（默认 MP4 / `libx264`）

| 标签 | `of=` | 后缀 | 允许的视频编码 | 允许的音频编码 | 回退音频 | 约束提示 |
| --- | --- | --- | --- | --- | --- | --- |
| MP4 | `mp4` | `.mp4` | H264 / H265 / VP9 | AAC / MP3 / AC3 / EAC3 / ALAC / FLAC / Opus | AAC | DTS、Vorbis 在 MP4 无标准标签，不列 |
| MKV | `matroska` | `.mkv` | H264 / H265 / VP9 | 上述全部 + DTS / MP2 / Vorbis | AAC | `mkv` 不是合法 `of=` 名，必须用 `matroska` |
| MOV | `mov` | `.mov` | H264 / H265 | AAC / MP3 / AC3 / EAC3 / ALAC / PCM | AAC | 只支持 H264 / H265 |
| AVI | `avi` | `.avi` | H264 | MP3 / AC3 / PCM | MP3 | 仅 H264 + MP3/PCM 音频 |
| WebM | `webm` | `.webm` | VP9 | Opus / Vorbis | Opus | 仅 VP9 视频 + Opus/Vorbis 音频；VP9 走 `libvpx-vp9`，不下发 x264/x265 的 `preset`，CRF 模式补 `b=0` |

### 纯音频（默认 MP3）

| 标签 | `of=` | `oac=` | 后缀 | 有损 | 说明 |
| --- | --- | --- | --- | --- | --- |
| MP3 | `mp3` | `libmp3lame` | `.mp3` | 是 | 默认格式 |
| M4A | `mp4` | `aac` | `.m4a` | 是 | mp4 封装的 AAC，可带元数据 / 封面 |
| AAC | `adts` | `aac` | `.aac` | 是 | ADTS 裸流，兼容性最差、体积最小 |
| WAV | `wav` | `pcm_s16le` | `.wav` | 否 | 无损，不下发码率 |
| OGG | `ogg` | `libvorbis` | `.ogg` | 是 | 按 Vorbis 质量编码，**不下发 `oacopts=b=`**（会让 mpv 不发 EndFile，整批卡在转码中） |
| FLAC | `flac` | `flac` | `.flac` | 否 | 无损，不下发码率 |

产物为 0 字节按失败上报并删除空文件；NVENC 编码器把 `crf` 转成 `cq`。

## 配置总表与出处

| 项 | 默认值 / 取值 | 出处 | 作用与边界 |
| --- | --- | --- | --- |
| 发版版本 | `1.2.17` | 项目根 `package.json` 顶层 `version` | 唯一真源；`Cargo.toml` 的 `0.1.3` 只是包标识 |
| 官网版本 | `v1.2.15` | `site/site.config.json` | 静态页通过 fetch 注入 `[data-site-version]`；独立于发版版本，需手动同步 |
| 官网下载地址 | `https://cnb.cool/supbose/rust/player/qsPlayer` | `site/site.config.json` 的 `downloadUrl` | 注入 `[data-site-download]` 链接 |
| 共享设置 | `qsCommon.prefs` | 各 bin 共同挂载 | 主题 / 认证默认项，保证多窗口外观一致 |
| 参数档案 / 历史 | `%APPDATA%\qsPlayer\qsplayer.db` | `src/store.rs`（rusqlite `bundled`） | 播放器历史 / 收藏、转码与剪裁档案共用 |
| 许可证 / TOTP 缓存 | `%APPDATA%` 下 DPAPI 保护文件 | `src/vault_license.rs` | 写盘用 `Global\qsVaultLicenseCacheLock` / `Global\qsVaultTotpCacheLock` 串行化；临时名 `<缓存>.<pid>.part`；损坏改名 `.corrupt-*-<纳秒>` |
| TOTP 信任期 | 30 天（`TOTP_TRUST_DAYS`） | `src/vault_license.rs` | 验码后从本次起算；qsVault 与 qsVaultList 共用缓存；连错 5 次冷却 30 秒 |
| 剪贴板清除 | 60 秒（`CLIPBOARD_SECRET_TTL`） | `src/shell.rs` | 敏感串复制后写空串覆盖；本应用内再次复制则让位 |
| 播放器投递收件箱 | `NamedInbox("Player")` | `src/main.rs` / `src/shell.rs` | 文件关联场景投递路径；冷启动清旧请求，300ms 唤醒线程取件 |
| 通用收件箱 | `%TEMP%\qs<名字>-inbox` | `src/shell.rs` | 500ms 轮询，先 `.tmp` 再 rename `.txt`，双轨编码 |
| ffmpeg 查找顺序 | exe `bin/` → exe 同级 → `C:/ffmpeg/bin` → `D:/ffmpeg/bin` → PATH | `src/ffmpeg.rs::ffmpeg_bin()` | 发布包把 ffmpeg / ffprobe 放 `bin/`；`ffplay.exe` 不进包 |
| 静态 CRT | `-C target-feature=+crt-static` | `.cargo/config.toml` | 发版 exe 不导入 VC++ 运行库 |
| 窗口枚举诊断 | `QS_DEBUG_WIN=1` | `src/win.rs` 及各调用点 | 输出 `EnumWindows` 诊断，排查 sibling 窗口定位 |
| 打包白名单 | 6 个 exe + `bin/` 下 DLL / ffmpeg / ffprobe + `fonts/` + `runtime/` | `scripts/package_release.py` | 包内 `README.txt` 的 exe 清单由 `EXE_FILES` 动态生成 |

## 验证命令（仓库根执行）

```bash
cargo check --bins                        # 全部 bin 编译检查
cargo test --bins -- --test-threads=1     # 权威串行基线：1219 passed / 1 ignored / 0 failed
cargo clippy --bin qsVaultList            # 协议相关改动后的静态检查
npm run package:check                     # 只校验静态 CRT、DLL SHA256 与白名单，不写文件
npm run package                           # 按白名单出 zip + sha256
```

## 注意事项

::: tip 口令不进 argv
`qsVault` 的口令只在窗口输入，绝不进 argv / 收件箱 / 环境变量，用完立即 `zeroize`。
:::

::: warning 两个版本号不要混用
发版只看 `package.json` 的顶层 `version`（当前 `1.2.17`），`Cargo.toml` 的 `0.1.3` 与 `site/site.config.json` 的 `v1.2.15` 都不是发版版本；官网页面显示的版本由后者单独控制，改版时需同步，否则用户看到的下载页版本会落后于实际包。
:::

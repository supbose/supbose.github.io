---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: '通用启动器各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
---

本页汇总 [完整客户端](/projects/launcher/dev/01-architecture.html)、[lite 精简版](/projects/launcher/guide/03-lite.html) 与 [pkgtool 打包工具](/projects/launcher/guide/02-pkgtool.html) 三个构建单元的第三方依赖清单。口径说明：版本逐字取自各自 Cargo.lock（两个客户端与 lite 共用的是 workspace 根 Cargo.lock，pkgtool 为 src-pkgtool/Cargo.lock）；协议为 SPDX 标识，双许可写 `MIT OR Apache-2.0`；windui / qsltd-updater-core 等本地路径依赖单独标注。版本取数时点为源码 v1.1.8。

## 启动器客户端（src-core + src-windui）

#### src-core（qsltd-updater-core）直接依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| serde | 1 | MIT OR Apache-2.0 | 配置与清单反序列化（derive） |
| serde_json | 1 | MIT OR Apache-2.0 | update.json / version.json 解析 |
| reqwest | 0.12 | MIT OR Apache-2.0 | HTTP 客户端，仅启用 json / stream / 系统 TLS / 系统代理特性 |
| semver | 1 | MIT OR Apache-2.0 | 版本号比较（更新判定、min_version 门槛） |
| tokio | 1 | MIT | 异步运行时，仅 rt-multi-thread / fs / io-util / time / sync |
| futures-util | 0.3 | MIT OR Apache-2.0 | 下载流式字节流处理 |
| sha2 | 0.10 | MIT OR Apache-2.0 | 包完整性 SHA256 校验 |
| hex | 0.4 | MIT OR Apache-2.0 | 校验值十六进制编码 |
| zip | 2 | MIT | 更新包解压，仅 deflate 特性（去 aes/bzip2/lzma/zstd 等） |
| flate2 | 1 | MIT OR Apache-2.0 | zip 的 deflate 后端，纯 Rust 实现 |
| chrono | 0.4 | MIT OR Apache-2.0 | 本地版本记录时间戳（UTC 秒级 RFC3339），仅 clock 特性 |

#### src-windui（launcherclient-windui）直接依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| windui | 0.39.1 | 本地 crate（MIT OR Apache-2.0） | **本地路径依赖**（`E:/cnb.cool/supbose/rust/wind-ui/wind-ui-rust`）：唯一 UI 框架，tiny-skia 自绘 + Win32/DirectWrite 原生窗口、托盘 |
| qsltd-updater-core | 1.1.8 | 本地 crate（MIT） | **路径依赖**（`../src-core`）：共享核心 |
| tokio | 1 | MIT | 下载/安装后台运行时 |
| png | 0.18 | MIT OR Apache-2.0 | 解码 `assets/icon.png` 作窗口/任务栏图标 |
| windows-sys | 0.61 | MIT OR Apache-2.0 | 取主屏尺寸给托盘浮窗定位（windui 未暴露屏幕信息 API） |
| embed-resource | 3 | MIT | 构建依赖：Windows exe 图标与版本资源嵌入 |

#### 关键传递依赖（版本以 Cargo.lock 为准）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| tokio | 1.54.1 | MIT（socket2 为 MIT OR Apache-2.0） | reqwest / hyper 共用的异步底座（mio 1.2.5、socket2 0.6.5） |
| reqwest | 0.12.28 | MIT OR Apache-2.0 | — |
| hyper | 1.13.0 | MIT（http 为 MIT OR Apache-2.0） | reqwest 底层 HTTP 实现（http 1.5.0、http-body 1.1.0） |
| native-tls | 0.2.18 | MIT OR Apache-2.0 | reqwest `default-tls` 在 Windows 的系统 TLS 通道 |
| schannel | 0.1.30 | MIT | Windows 原生 TLS（不打包 rustls/OpenSSL，走系统证书库） |
| serde | 1.0.229 / serde_json 1.0.154 | MIT OR Apache-2.0 | 全链路序列化 |
| zip | 2.6.1 | MIT | — |
| flate2 | 1.1.11 | MIT OR Apache-2.0（miniz_oxide 另含 Zlib） | deflate 解压（miniz_oxide 后端） |
| sha2 | 0.10.9 | MIT OR Apache-2.0 | — |
| chrono | 0.4.45 | MIT OR Apache-2.0 | — |
| windows-sys | 0.52.0 / 0.59.0 / 0.61.2 | MIT OR Apache-2.0 | 各 Windows API 绑定共用（根 Cargo.lock 中三个大版本并存，分别服务不同依赖） |
| png | 0.18.1 | MIT OR Apache-2.0 | — |

<p class="tip tip-launcher">workspace 统一依赖解析：src-core、src-windui 与 lite 共享同一份根 Cargo.lock，一条 `cargo build` 覆盖三个 crate，共享依赖只编一遍。src-pkgtool 被 workspace `exclude`，见其独立文档页。</p>

## 精简版（lite）

lite 是 workspace 的第三个成员，复用 `src-core` 后端与本地 `windui`，自身只声明 4 个直接依赖（含构建依赖），因此产物更轻。版本取根 Cargo.lock。

#### lite（crate `lite`）直接依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| windui | 0.39.1 | 本地 crate（MIT OR Apache-2.0） | **本地路径依赖**（`../../wind-ui-rust`）：与完整客户端同一 UI 框架，六态模态弹窗自绘 |
| qsltd-updater-core | 1.1.8 | 本地 crate（MIT） | **路径依赖**（`../src-core`）：复用 cli / config / manifest / download / install / flow 等全部后端逻辑 |
| tokio | 1（锁定 1.54.1） | MIT | 后台启动检查线程自建运行时，仅 rt-multi-thread / fs / io-util / time |
| embed-resource | 3（锁定 3.0.12） | MIT | 构建依赖：`lite/build.rs` 调系统 `rc.exe` 把 `version.rc` 图标与版本信息嵌入 exe |

lite 的传递依赖（reqwest / zip / sha2 / serde 等）全部经由 `qsltd-updater-core` 引入，与上表「关键传递依赖」一致，不重复列出。lints 配置：Rust 层 `unused_imports` / `unused_variables` / `dead_code` 设为 allow，Clippy 层 `unwrap_used = deny`、`expect_used = warn`、`print_stdout = warn`。

## 打包工具（src-pkgtool）

#### 直接依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| windui | 0.39.1 | 本地 crate（MIT OR Apache-2.0） | **本地路径依赖**（`E:/cnb.cool/supbose/rust/wind-ui/wind-ui-rust`）：与主项目统一的 UI 框架 |
| zip | 2 | MIT | zip 压缩（含 SHA256 分卷打包） |
| sha2 | 0.10 | MIT OR Apache-2.0 | SHA256 计算 |
| hex | 0.4 | MIT OR Apache-2.0 | 字节十六进制编码 |
| serde | 1 | MIT OR Apache-2.0 | 配置序列化（derive），存入 SQLite |
| serde_json | 1 | MIT OR Apache-2.0 | 项目配置与 version.json 清单生成 |
| rusqlite | 0.32 | MIT | 本地数据存储（多项目配置、当前项目选择），`bundled` 特性静态编入 SQLite，exe 免外部 DLL |
| chrono | 0.4 | MIT OR Apache-2.0 | 发布时间 UTC ISO8601（对齐旧 Python 实现），仅 clock 特性 |
| walkdir | 2 | Unlicense OR MIT | 目录递归收集待打包文件 |
| regex | 1 | MIT OR Apache-2.0 | 版本号格式校验 |
| rfd | 0.14 | MIT | 原生文件 / 目录选择对话框（Windows 走系统对话框） |
| ico | 0.4 | MIT | 解码 `assets/icon.ico` 为窗口图标 RGBA |
| embed-resource | 3 | MIT | 构建依赖：Windows exe 图标资源嵌入 |

#### 关键传递依赖（版本以 src-pkgtool/Cargo.lock 为准）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| libsqlite3-sys | 0.30.1 | MIT（捆绑的 SQLite 为公有领域） | rusqlite `bundled` 静态编入的 SQLite C 库 |
| zip | 2.6.1 | MIT | — |
| serde | 1.0.229 / serde_json 1.0.154 | MIT OR Apache-2.0 | — |
| sha2 | 0.10.9 | MIT OR Apache-2.0 | — |
| regex | 1.13.2 | MIT OR Apache-2.0 | — |
| walkdir | 2.5.1 | Unlicense OR MIT | — |
| chrono | 0.4.45 | MIT OR Apache-2.0 | — |
| ico | 0.4.0 | MIT | — |
| rfd | 0.17.2 | MIT | windui 另引入一份对话框依赖（与直接依赖 0.14.1 并存） |
| windows-sys | 0.48.0 / 0.61.2 | MIT OR Apache-2.0 | rfd 与 windui 的 Windows API 绑定（编译期偶发崩溃即来自此处，故独立宽松 profile） |

<p class="tip tip-launcher">rusqlite / libsqlite3-sys 本身按 MIT 发布；`bundled` 特性静态编入的 SQLite C 源码按公有领域（public domain）释出，无额外许可义务。</p>

---
layout: DocLayout
sidebar: false
title: '架构与构建单元'
tagline: '客户端与打包工具的分层、协作链路、workspace 排除原因与关键模块'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcher 仓库有三个独立构建单元，`launcherclient` 与 `lite` 两个客户端共用后端、通过 `version.json` 清单契约与打包工具协作：

- **完整客户端**（workspace 内）：`qsltd-updater-core`（src-core，无 UI 共享核心）+ `launcherclient-windui`（src-windui，wind-ui-rust 原生界面壳）→ `launcherclient.exe`
- **精简版客户端**（workspace 内第三个成员）：`lite`（复用 `src-core` 后端 + 本地 `windui`，自带六态模态弹窗 UI）→ `lite.exe`
- **打包工具**（workspace 外）：`qsltd-pkgtool`（src-pkgtool）→ `pkgtool.exe`

本篇面向维护者讲清分层、模块职责、一次更新的调用链路，以及为什么 pkgtool 被排除在 workspace 之外。版本与依赖见[依赖页](/projects/launcher/deps.html)；lite 的使用与打包见[lite 精简版下载器](/projects/launcher/guide/03-lite.html)。

## 核心特性

### 客户端分层

- **`src-core`（qsltd-updater-core）**：与界面无关的共享核心，两个客户端共用。承载配置读取（`config.rs`）、清单拉取（`manifest.rs`）、下载（`download.rs` / `parts.rs`，含 `DownloadPause` 暂停控制）、校验、解压安装（`install.rs`）、版本清理（`cleanup.rs`）、必要库检测（`prereq.rs`）、服务处理（`services.rs`）、单实例（`instance.rs`）与提权（`elevation.rs`）等后端逻辑；UI 编排统一收敛在 `flow.rs`，阶段进度经 `PhaseHandle` 快照推给界面。提权前先写告知快照，提权副本携带续跑标记自动续跑。
- **`src-windui`（launcherclient-windui）**：完整客户端的 wind-ui-rust 原生 UI 壳（tiny-skia 自绘 + Win32/DirectWrite），`main.rs` / `app.rs` / `views.rs` / `state.rs` / `theme.rs`，产出 `launcherclient.exe`。状态屏 18 个预览阶段（`--preview --stage 0-17`，含必要库 6 屏与手动安装屏）。
- **`lite`**：精简版 UI 壳，`main.rs` / `state.rs` / `views.rs` / `theme.rs` / `icon_norm.rs`，产出 `lite.exe`。六态固定框体（440×380）+ 检测超时 / 下载暂停两个特化态，启动即隐藏窗口后台检测、20 s 看门狗、Ctrl+Alt+U 兜底唤起、运行期 SVG viewBox 自动规范化。默认无服务 / 不提权 / 无插件。

两个 UI 壳都已完全弃用 egui/eframe 与 Tauri 方案，共用同一本地 `windui` 路径依赖。

### 关键模块职责（src-core）

| 模块 | 职责 |
| --- | --- |
| `cli.rs` | 命令行参数解析，未知参数仅警告不中断；`CLI_SPECS` 为对外参数文档的唯一来源，由 `gen_cli_docs` 校验一致性 |
| `config.rs` | update.json 读取与优先级合并；多地址 `OneOrMany`，生成路径记录 |
| `manifest.rs` / `local_manifest.rs` | 服务端清单拉取与本地版本记录 |
| `download.rs` / `parts.rs` | 断点续传、并发分卷下载；`DownloadPause` 的 `pause` / `resume` / `wait_while_paused` 与 `PAUSED_BADGE` 暂停态注入 |
| `flow.rs` / `phase.rs` | 更新流程编排与阶段快照；提权前写告知、续跑判定日志 |
| `install.rs` / `disk.rs` | 解压安装到版本目录、磁盘布局 |
| `prereq.rs` | 必要库探测与静默安装 |
| `elevation.rs` / `instance.rs` | 按需 UAC 提权、单实例互斥 |
| `defaults.rs` | 内置默认值与 `QSLTD_*` 烘焙 |

### 打包工具独立的原因

本 crate 刻意**不进 workspace**（根 Cargo.toml `exclude`）：workspace 的 release profile 全局唯一、成员无法覆盖，纳入会破坏其规避 windows-sys 编译崩溃的宽松 release 设置（`opt-level = 2`、`lto = false`、`codegen-units = 16`），因此自带独立的 Cargo.lock 与构建配置。

## 协作链路

一次完整更新从分发到落地：

1. **分发方**用 pkgtool 登记要分发的文件与目录，填版本号、更新日志与 CDN 前缀，五阶段打包产出分卷 zip + SHA256 + version.json。
2. **上传**分卷包与清单到对应 CDN（多镜像各一份）。
3. **客户端**读 update.json 定位更新源 → 短超时并发探测镜像（硬断网用缓存秒开）→ 拉清单 → 并发下载分卷（断点续传）→ SHA256 校验 → 解压安装到 `app_<version>` → 必要库补齐 → 拉起目标程序 → 清理旧版本目录至 `max_versions`。

数据落点：`%APPDATA%\<app_name>\` 下的 `app.json`（版本）、`app\app_<版本>\`（安装）、`downloads\`（缓存）、`logs\updater.log`（诊断）；无服务端状态写回。

## 技术栈

- 后端核心（两个客户端共用）：serde / serde_json / reqwest / semver / tokio / sha2 / zip / flate2 / chrono
- 完整客户端 UI：windui 0.39.1（本地 crate）、png、windows-sys、embed-resource
- lite 精简版：windui、qsltd-updater-core、tokio、embed-resource（仅 4 个直接依赖）
- 打包工具：windui、zip、sha2、rusqlite（bundled SQLite）、regex、rfd、walkdir
- 完整版本与协议见[依赖页](/projects/launcher/deps.html)。

## 一次更新的完整调用链

从分发方到客户端落地，数据经过的每个模块：

```text
【分发方】pkgtool.exe
   walkdir 登记文件 → 分卷 zip → sha256 → version.json
   └─ 上传 CDN（每镜像一份清单+分卷）

【客户端】launcherclient.exe / lite.exe（共用 src-core 后端）
   cli.rs       解析参数（CLI_SPECS 为文档唯一来源，未知参数仅警告）
      ↓
   config.rs    读 update.json，优先级合并（CLI > 文件 > defaults）
      ↓
   manifest.rs  短超时并发探测多镜像 → 取最先成功的清单
      │  └─ lite 另加 20s 检测看门狗，假死切「检测超时」态
      ↓
   semver       比较 version / min_version → 决定 Stage
      ↓
   flow.rs      编排：Downloading → Installing → Done/ForceUpdate/Error
      │  ├─ 每阶段经 PhaseHandle 写快照，推给各自 UI（windui 状态屏 / lite 六态弹窗）
      │  └─ 提权前先写告知快照；提权副本带续跑标记自动续跑
      ↓
   parts.rs     并发下载分卷，断点续传，逐卷比对 part_sha256
      │  └─ DownloadPause 注入「已暂停」态，.part 保留断点
      ↓
   install.rs   整包 sha256 → 解压到 app_<version>（受 extract_limits 钳制）
      ↓
   prereq.rs    探测必要库 → 缺则从 _prereq/ 或下载静默安装（lite 默认关闭）
      ↓
   services.rs  处理服务占用（停旧服务/重启；lite 默认空数组不处理）
      ↓
   elevation.rs 按需 UAC 提权；instance.rs 保证单实例
      ↓
   cleanup.rs   启动成功后清理旧版本至 max_versions
```

## 状态快照的线程模型

`PhaseHandle` 是共享快照（`Arc<Mutex<Option<PhasePayload>>>` + 原子标志），后台线程写、UI 线程读：

- 阶段进度、字节数、速度、暂停态都通过 `handle` 发布，不直接操作 UI
- `PhasePayload.stage` 是字符串（由 `Stage.as_str()` 生成），UI 的 `stage_key` 据此分流渲染
- 错误分两型：``generic error` 与 `update check failed`，分别由 `PhasePayload::error` / `check_error` 构造——排障时看哪型能定位失败阶段
- `failed_stage` 字段记录失败发生在哪个阶段，配合 `logs/updater.log` 定位

## 为什么 pkgtool 排除在 workspace 外

根 `Cargo.toml` 的 `exclude` 刻意不包含 `src-pkgtool`，原因是 **workspace 的 release profile 全局唯一、成员无法覆盖**：

| 设置 | pkgtool 需要 | workspace 默认 | 冲突 |
| --- | --- | --- | --- |
| `opt-level` | 2 | 3 | 高优化触发 windows-sys 编译崩溃 |
| `lto` | false | true | 同上 |
| `codegen-units` | 16 | 1 | 同上 |

所以 pkgtool 自带独立的 `Cargo.lock` 与构建配置。**改动时别把它纳进 workspace**，否则会重现 windows-sys 编译崩溃。

## 注意事项

::: tip 关键设计
客户端核心编排在 `src-core/flow.rs`；状态屏由 `stage_key` 快照驱动；必要库探测与静默安装参数固定在代码中，不从清单下发命令——被改写的清单不构成任意命令执行入口。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 改配置字段 | 同步 `config.rs` 结构、`defaults.rs` 默认值、站点 reference 配置页 |
| 加状态屏 | 改 `phase.rs` 阶段定义 + windui 状态屏渲染，并用 `--preview --stage` 验证 |
| 改 pkgtool release 设置 | 保留宽松 profile，勿纳入 workspace |

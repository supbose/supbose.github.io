---
layout: DocLayout
sidebar: false
title: '架构与构建单元'
tagline: '客户端与打包工具的分层、协作链路与 workspace 排除原因'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcher 仓库有两个独立构建单元，通过 `version.json` 清单契约协作：

- **客户端**（workspace 内）：`qsltd-updater-core`（src-core，无 UI 共享核心）+ `launcherclient-windui`（src-windui，wind-ui-rust 原生界面壳）→ `launcherclient.exe`
- **打包工具**（workspace 外）：`qsltd-pkgtool`（src-pkgtool）→ `pkgtool.exe`

## 核心特性

### 客户端分层

- **`src-core`（qsltd-updater-core）**：与界面无关的共享核心，承载配置读取、清单拉取、下载、校验、解压安装、版本清理、必要库检测、服务处理、单实例与提权等全部后端逻辑；UI 编排统一收敛在 `flow` 模块，阶段进度经 `PhaseHandle` 快照推给界面
- **`src-windui`（launcherclient-windui）**：wind-ui-rust 原生 UI 壳（tiny-skia 自绘 + Win32/DirectWrite），产出 `launcherclient.exe`。已完全弃用 egui/eframe 与 Tauri 方案

### 打包工具独立的原因

本 crate 刻意**不进 workspace**（根 Cargo.toml `exclude`）：workspace 的 release profile 全局唯一、成员无法覆盖，纳入会破坏其规避 windows-sys 编译崩溃的宽松 release 设置（`opt-level = 2`、`lto = false`、`codegen-units = 16`），因此自带独立的 Cargo.lock 与构建配置。

## 协作链路

1. **分发方**用 pkgtool 登记要分发的文件与目录，填版本号、更新日志与 CDN 前缀，五阶段打包产出分卷 zip + SHA256 + version.json
2. **上传**分卷包与清单到对应 CDN
3. **客户端**读取 update.json 定位更新源，并发探测镜像 → 拉取清单 → 下载分卷（断点续传）→ SHA256 校验 → 解压安装到版本目录 → 必要库补齐 → 拉起目标程序

## 技术栈

- 后端核心：serde / serde_json / reqwest / semver / tokio / sha2 / zip / flate2 / chrono
- UI：windui 0.39.1（本地 crate）、png、windows-sys、embed-resource
- 打包工具：windui、zip、sha2、rusqlite（bundled SQLite）、regex、rfd、walkdir
- 完整版本与协议见[依赖页](/projects/launcher/deps.html)

## 注意事项

::: tip 关键模块
客户端的核心编排在 `src-core` 的 `flow` 模块；状态屏由 `stage_key` 快照驱动；必要库探测与静默安装参数固定在代码中，不从清单下发命令。
:::

---
layout: DocLayout
sidebar: false
title: '架构与组件'
tagline: '配置台分层、五阶段打包流程与临时脚本机制'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 由图形化配置台（Rust/windui）+ Inno Setup 模板 + 随包编译器组成。本篇面向维护者讲清配置台怎么分层、一次打包走哪几步、临时脚本机制如何保证模板不被改写。配置字段见[配置项](/projects/innokit/reference/01-configuration.html)。

## 核心特性

### 配置台分层

- **入口**：`release/inno-build-gui.exe`（Rust/windui），启动居中，release 版无控制台。
- **源码**：`gui-rust/src/` 的 `main.rs`（界面与事件）、`config.rs`（build.json 读写 / 校验 / profiles）、`compile.rs`（后台编译与进度）。
- **资源**：`gui-rust/assets/`（窗口图标）、`version.rc`（exe 图标 + 版本信息）、`build.rs`（资源嵌入）。

### 五阶段打包流程

1. **读取界面配置**：版本 / GUID / app 信息 / switches / extraSources。
2. **校验**：版本号 `x.y.z`、GUID 格式、sourceMain 与 extraSources 路径存在、dest 不越界。
3. **渲染临时脚本**：由 `Main.iss` 模板 + 当前配置生成 `Main.temp.<pid>.<随机>.iss`。
4. **后台编译**：调用随包 `ISCC.exe`，进度条按编译阶段推进（ISCC 无百分比输出）；成功满格变绿，失败标红停在失败阶段。
5. **清理与写回**：删除临时脚本；**只有编译成功才写回 `build.json`**，失败 / 超时保持原值。

### 临时脚本机制

`Main.iss` 作为只读模板永不改写。每次打包生成带 pid 与随机数的临时脚本，编译结束自动清理——这样多项目 / 并发打包不会互相污染模板，失败也不留中间态。

## 技术栈

- 配置台：Rust + windui（桌面 GUI），release 版无控制台
- 编译器：Inno Setup 6.7.3 Unicode（随包最小集约 12 MB）
- 配置：标准 JSON（`build.json`），多项目在 `profiles/`
- 构建脚本：`scripts/build_gui_rust.py`（Python 仅用于构建配置台，运行时不需要）

完整依赖见[依赖页](/projects/innokit/deps.html)。

## 注意事项

::: tip 配置与模板解耦
改打包行为优先改 `build.json` 字段或 `extraSources`，不要改 `Main.iss` 模板；模板改动会绕过配置台校验，且可能被下次打包流程忽略。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 改配置台源码 | 改完跑 `py -3 scripts/build_gui_rust.py` 重新构建到 release/，并确认 `release/inno/` 资源齐全 |
| 加配置字段 | 同步 `gui-rust/src/config.rs`、README 第 3 节、本文档站 reference 页 |
| 改打包流程 | 注意「成功才写回」与临时脚本清理必须保留，避免失败留脏配置 |

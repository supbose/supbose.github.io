---
layout: DocLayout
sidebar: false
title: 'Launcher 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

通用启动器是面向 Windows 的程序分发与安装工具，把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」做成一条无人值守链路；同一仓库还包含精简版启动下载器 lite 与图形化打包工具 pkgtool。仓库有三个构建单元：完整客户端（src-core + src-windui）、精简版（lite）与打包工具（src-pkgtool），前两者共用 `src-core` 后端，三者通过 `version.json` 清单契约协作。

本页是全部文档的索引，按「使用指南 / 参考手册 / 部署运维 / 开发维护」四类组织，共 10 篇。每篇都可以单独阅读，跨篇引用使用站内链接。

- 当前版本：`1.1.8`（以 `newLauncherclient/package.json` 为准，与 workspace / pkgtool 版本一致）
- 平台：Windows x64，Rust edition 2024（`rust-version = 1.99.1`）
- UI：wind-ui-rust（tiny-skia 自绘 + Win32/DirectWrite），已弃用 egui/eframe 与 Tauri；lite 沿用同一 UI 框架

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 终端用户使用](/projects/launcher/guide/01-end-user.html) | 双击升级全流程、界面状态屏、断网放行、后台托盘、下载暂停 |
| [02 pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html) | 打包工具界面、五阶段流水线、多镜像清单、必要库配置 |
| [03 lite 精简版下载器](/projects/launcher/guide/03-lite.html) | 模态弹窗六态、无服务/不提权/无插件边界、自定义阶段图标、打包命令与排障 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 配置项](/projects/launcher/reference/01-configuration.html) | update.json 全表、构建期默认值、数据目录 |
| [02 命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html) | 命令行参数、`--check-only` 退出码、version.json 字段 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与发版](/projects/launcher/deploy/01-build-and-release.html) | 构建命令、发版脚本、版本目录隔离与回滚 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与构建单元](/projects/launcher/dev/01-architecture.html) | 三个构建单元的分层、协作链路、workspace 排除原因 |
| [02 故障排查](/projects/launcher/dev/02-troubleshooting.html) | 编译、校验、必要库、打包常见问题 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/launcher/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **终端用户**：从 [01 终端用户使用](/projects/launcher/guide/01-end-user.html) 开始；只需轻量下载器时读 [03 lite 精简版](/projects/launcher/guide/03-lite.html)。
- **分发方**：读 [02 pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html) + [命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)；打 lite 包见 [lite 打包](/projects/launcher/guide/03-lite.html)。
- **开发者**：读 [架构与构建单元](/projects/launcher/dev/01-architecture.html) → [配置项](/projects/launcher/reference/01-configuration.html)。

## 文档约定

- **命令执行目录**：完整客户端与 lite 在仓库根执行 `cargo build --release`（lite 为 `-p lite`，或用 `npm run lite:build` 打包）；打包工具须进入 `src-pkgtool` 目录单独构建（被根 `Cargo.toml` 的 `exclude` 排除，自带独立 Cargo.lock 与宽松 release profile）。每篇「快速上手」会再次标注执行目录。
- **源码路径写法**：`src-core/`（qsltd-updater-core，与 UI 无关的共享核心，两个客户端共用）、`src-windui/`（launcherclient-windui，完整客户端的 wind-ui-rust 界面壳）、`lite/`（lite，精简版启动下载器）、`src-pkgtool/`（qsltd-pkgtool，图形化打包工具）。跨篇引用按仓库根相对路径书写。
- **环境变量前缀**：`QSLTD_*`（构建期烘焙与运行时覆盖项，完整清单见[配置项](/projects/launcher/reference/01-configuration.html)）。
- **链接规则**：跨页一律写真实 `.html` 路径（`cleanUrls: false`），同一专题目录内部可用相对 `.md`；一篇内不混用两种风格。
- **版本真源**：`newLauncherclient/package.json` 顶层 `version`（当前 `1.1.8`），与根 `Cargo.toml` 的 `[workspace.package] version`、`src-pkgtool/Cargo.toml` 一致。`projects.js` 与总览页 `version` 必须与它一致；根 `Cargo.lock` 与 `src-pkgtool/Cargo.lock` 只管依赖版本，不是产品版本。
- **数据路径**：统一写 `%APPDATA%/` 模式，不写具体用户目录；客户端的 `app.json`、版本目录、下载缓存与日志都在该模式下。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码冲突时以谁为准？</h4>
    <p>以源码和配置清单为准。本文所有路径、默认值、退出码与字段名都从仓库取证；若源码已改而文档未同步，请按源码执行并把差异反馈给维护者，不要按旧文档改代码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么站内链接要写 .html？</h4>
    <p>站点配置 <code>cleanUrls: false</code>，Markdown 会被发布成同名 HTML；写 <code>.md</code> 会得到 404。又因为 <code>ignoreDeadLinks: true</code>，构建不会替你检查死链，所以索引表里的每条链接都要人工核对目标文件存在。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 pkgtool 没有并进 workspace？</h4>
    <p>workspace 的 release profile 全局唯一、成员无法覆盖；pkgtool 需要宽松设置规避 windows-sys 编译崩溃，因此被 <code>exclude</code>，自带 Cargo.lock。这是历史决策，改动前先读[架构与构建单元](/projects/launcher/dev/01-architecture.html)。</p>
  </div>
</div>

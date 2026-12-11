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

通用启动器是面向 Windows 的程序分发与安装工具，把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」做成一条无人值守链路；同一仓库还包含一个图形化打包工具 pkgtool，供分发方制作更新包。仓库分客户端（src-core + src-windui）与打包工具（src-pkgtool）两个构建单元，通过 `version.json` 清单契约协作。

本页是全部文档的索引，按「使用指南 / 参考手册 / 部署运维 / 开发维护」四类组织，共 9 篇。每篇都可以单独阅读，跨篇引用使用站内链接。

- 当前版本：`1.1.5-beta.0`（以 `newLauncherclient/package.json` 为准）
- 平台：Windows x64，Rust edition 2024（`rust-version = 1.99.1`）
- UI：wind-ui-rust（tiny-skia 自绘 + Win32/DirectWrite），已弃用 egui/eframe 与 Tauri

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 终端用户使用](/projects/launcher/guide/01-end-user.html) | 双击升级全流程、界面状态屏、断网放行、后台托盘 |
| [02 pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html) | 打包工具界面、五阶段流水线、多镜像清单、必要库配置 |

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
| [01 架构与构建单元](/projects/launcher/dev/01-architecture.html) | 两个 crate 的分层、协作链路、workspace 排除原因 |
| [02 故障排查](/projects/launcher/dev/02-troubleshooting.html) | 编译、校验、必要库、打包常见问题 |

## 推荐阅读路径

- **终端用户**：从 [01 终端用户使用](/projects/launcher/guide/01-end-user.html) 开始。
- **分发方**：读 [02 pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html) + [命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)。
- **开发者**：读 [架构与构建单元](/projects/launcher/dev/01-architecture.html) → [配置项](/projects/launcher/reference/01-configuration.html)。

## 文档约定

正文首行是返回总览的链接；主标题一律 `##`；站内链接写真实 `.html` 路径；提示块用 `::: tip` / `::: warning`。依赖版本以 Cargo.lock 为准。

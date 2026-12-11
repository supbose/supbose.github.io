---
layout: DocLayout
sidebar: false
title: 'inno-kit 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 是基于 Inno Setup 6.7.3 的 Windows 安装包制作模板 + Rust 图形配置台，配置集中在 `release/inno/build.json`、模板脚本不改动。本页按四类组织全部 6 篇文档。

- 产品版本：`1.1.6`（以 `release/inno/build.json` 为准）
- 平台：Windows x64；GUI 为 windui（tiny-skia 软渲染 + Win32/DirectWrite）
- 构建单元：唯一 `gui-rust/` 配置台；编译器随包携带 `release/Inno Setup/ISCC.exe`

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 制作安装包](/projects/innokit/guide/01-build-installer.html) | 直接出包、版本与 GUID 操作、多项目、附加来源、便携版 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 配置项](/projects/innokit/reference/01-configuration.html) | build.json 全字段、编译器探测、产物目录、环境变量 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/innokit/deploy/01-build-and-release.html) | 重新构建配置台、发布布局、安装包排障 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与组件](/projects/innokit/dev/01-architecture.html) | 配置台分层、打包流程、产物生成 |
| [02 故障排查](/projects/innokit/dev/02-troubleshooting.html) | 版本同步、附加来源限制、打包失败 |

## 推荐阅读路径

- **出包用户**：直接读 [01 制作安装包](/projects/innokit/guide/01-build-installer.html)。
- **改配置**：读 [配置项](/projects/innokit/reference/01-configuration.html)。
- **改源码**：读 [架构与组件](/projects/innokit/dev/01-architecture.html) → [构建与发布](/projects/innokit/deploy/01-build-and-release.html)。

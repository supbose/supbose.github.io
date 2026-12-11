---
layout: DocLayout
sidebar: false
title: 'ui-kit 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 是基于 egui 0.37 的独立 UI 组件库：57 个组件模块分 6 组、令牌化主题、按需编译，无可执行文件。本页按四类组织全部 6 篇文档。

- 当前版本：`0.0.3`（Cargo.toml），MIT 协议
- 工具链：edition 2024，`rust-version = 1.99.1`，egui 0.37
- 依赖里已移除 eframe，宿主应用自带渲染后端

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 快速上手](/projects/uikit/guide/01-getting-started.html) | 引入 crate、安装主题字体、组件用法、按需编译 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 组件与配置参考](/projects/uikit/reference/01-components-and-config.html) | 57 个模块分组、feature 对照、主题与字体配置 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/uikit/deploy/01-build-and-release.html) | 验证命令、集成检查、发布包内容 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与模块](/projects/uikit/dev/01-architecture.html) | 组件组织、令牌主题、图标与字体方案 |
| [02 已知边界与FAQ](/projects/uikit/dev/02-known-limits.html) | 工具链、无障碍、Toast 等边界 |

## 推荐阅读路径

- **集成方**：[01 快速上手](/projects/uikit/guide/01-getting-started.html) → [组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。
- **维护方**：[架构与模块](/projects/uikit/dev/01-architecture.html) → [已知边界与FAQ](/projects/uikit/dev/02-known-limits.html)。

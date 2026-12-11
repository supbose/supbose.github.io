---
layout: DocLayout
sidebar: false
title: 'rbump 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 是零 Node 依赖的 Rust 版本管理 CLI：九种升级类型、双生态（package.json / Cargo.toml）、Git 集成与 CHANGELOG 生成。本页按四类组织全部 6 篇文档。

- 当前版本：`0.1.2`（Cargo.toml），MIT 协议
- 平台：Windows / Linux / macOS，需要系统 git CLI
- 配置格式：仅 TOML / YAML（不支持 JS 生态的 .ts 配置）

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 快速上手](/projects/rbump/guide/01-getting-started.html) | 单包零配置、Rust 模式、Monorepo、交互式与 CI 用法 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 命令与配置参考](/projects/rbump/reference/01-cli-and-config.html) | 九种升级类型、全部选项、.rbump.config 字段 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 安装与验证](/projects/rbump/deploy/01-install-and-verify.html) | cargo install、发版产物、验证命令 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与安全](/projects/rbump/dev/01-architecture.html) | 源码分层、双生态 Provider、发布白名单与路径安全 |
| [02 故障排查](/projects/rbump/dev/02-troubleshooting.html) | 零配置默认、TS 版差异、CI 非交互、验证命令 |

## 推荐阅读路径

- **使用者**：[01 快速上手](/projects/rbump/guide/01-getting-started.html) → [命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。
- **维护者**：[架构与安全](/projects/rbump/dev/01-architecture.html) → [故障排查](/projects/rbump/dev/02-troubleshooting.html)。

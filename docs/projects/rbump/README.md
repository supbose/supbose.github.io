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

rbump 是一款纯 Rust 实现的版本管理工具，支持单包 / Monorepo、Node / Rust 双生态，自动完成版本递增、git commit / tag / push 与 CHANGELOG 生成。本页按四类组织全部 8 篇文档，每篇可单独阅读。集成使用者通常先看使用指南与参考手册，开发者再看部署运维与开发维护。

- 当前版本：`0.1.2`（以 `Cargo.toml` 为准），MIT 协议
- 运行时要求：系统 git ≥ 2.x 且在 PATH；目标项目须为 git 仓库；Node.js 不需要
- 编译要求（仅自建时）：Rust ≥ 1.75，Windows 需 MSVC 链接器
- 配置：仅 `.rbump.config.toml / .yaml / .yml`，字段 camelCase

## 文档分类

### 使用指南

面向使用者，从环境准备到三种运行模式与版本类型，按操作顺序展开。

| 文档 | 内容 |
| --- | --- |
| [01 快速上手](/projects/rbump/guide/01-getting-started.html) | 环境、单包 / Rust / Monorepo / 路径 / 交互模式、dry-run、九种升级类型、首次发版验证 |

### 参考手册

面向需要精确查参数的用户，给 CLI 全参、配置字段全表、双生态差异与安全边界。

| 文档 | 内容 |
| --- | --- |
| [01 命令与配置参考](/projects/rbump/reference/01-cli-and-config.html) | 位置参数与全部选项、配置三段全字段表、版本类型规则、tag 命名、发布与安全 |

### 部署运维

覆盖工具链安装、构建、放入 PATH 与卸载，面向新环境从零搭建。

| 文档 | 内容 |
| --- | --- |
| [01 安装与验证](/projects/rbump/deploy/01-install-and-verify.html) | 分平台装 Rust / git、源码构建、三种安装方式、验证命令、卸载 |

### 开发维护

面向 rbump 自身维护者，讲架构模块、设计决策与故障排查。

| 文档 | 内容 |
| --- | --- |
| [01 架构与安全](/projects/rbump/dev/01-architecture.html) | 模块划分、VersionProvider、git 外调、安全约束、与原 TS 版差异 |
| [02 故障排查](/projects/rbump/dev/02-troubleshooting.html) | 链接器、命令找不到、清单文件、脏工作区、配置未生效等按症状处理 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/rbump/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **第一次使用**：[安装与验证](/projects/rbump/deploy/01-install-and-verify.html) → [快速上手](/projects/rbump/guide/01-getting-started.html)，先跑 dry-run 再正式发版。
- **配置 Monorepo**：[快速上手·Monorepo](/projects/rbump/guide/01-getting-started.html) → [命令与配置参考·配置字段](/projects/rbump/reference/01-cli-and-config.html)。
- **接入 CI**：[快速上手·dry-run](/projects/rbump/guide/01-getting-started.html) → [故障排查](/projects/rbump/dev/02-troubleshooting.html)（非交互环境脏工作区处理）。
- **维护 rbump**：[架构与安全](/projects/rbump/dev/01-architecture.html) → [命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。

## 文档约定

- 示例命令默认在**目标项目根目录**执行（且须为 git 仓库）；涉及 rbump 自身构建的命令会注明在 rbump 仓库根目录。
- 源码路径写成相对仓库根目录的形式（`src/core/version.rs`、`src/config/schema.rs`），便于直接定位。
- 配置字段用 camelCase，CLI 选项用 kebab-case；版本号示例基于当前版本 0.1.2。
- 站内链接写真实 `.html` 路径（本站 `cleanUrls: false`）。
- 事实口径：版本取 `Cargo.toml`，配置字段与默认值取 `docs/GETTING-STARTED.md` 第 7 节与 `docs/DEVELOPMENT.md` 第 4 节，模块划分取 `src/` 目录与 DEVELOPMENT.md。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是 0.1.2 的实现；配置字段与默认值、CLI 选项、升级类型规则分别以 <code>docs/GETTING-STARTED.md</code>、<code>src/cli/args.rs</code>、<code>src/utils/semver.rs</code> 为真源。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要强调 .html 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/rbump/…</code> 形式，否则会 404。</p>
  </div>
</div>

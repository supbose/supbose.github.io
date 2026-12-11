---
layout: DocLayout
sidebar: false
title: rbump
tagline: '企业级版本管理工具，纯 Rust 实现、零 Node 依赖，支持单包和 Monorepo'
tags: [CLI, Rust, 工具]
icon: /icons/rbump.svg
iconBg: 'linear-gradient(135deg, rgba(165,214,255,0.22), rgba(165,214,255,0.06))'
github: https://cnb.cool/mznjs/rbump
download: ''
website: ''
version: v0.1.2
platform: 'Windows / Linux / macOS'
type: 命令行工具
stack: Rust
---

rbump 是一款版本号升级命令行工具（crate `rbump` v0.1.2，edition 2021，MIT 协议），用于在发布新版本时快速提升版本号、自动提交 Git、打 Tag、推送，并生成 CHANGELOG。它是原 TS 版版本管理工具的独立 Rust 重写：**零 Node.js 依赖**——不依赖 npm、不引入任何 JS 运行时，配置只支持 TOML / YAML 两种格式，但可同时处理 Node 项目的 `package.json` 与 Rust 项目的 `Cargo.toml`。

单一构建单元：一个 crate 产出一个 `rbump` 可执行文件（`[[bin]]` 指向 `src/main.rs`，另有同名 `src/lib.rs` 供集成测试复用）。源码分层为 `cli`（参数解析与交互）、`config`（TOML/YAML 加载与校验）、`core`（版本管理 / Git / CHANGELOG / 双生态 Provider）、`utils`（路径 / 安全 / semver / 日志）。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [rbump 文档中心](/projects/rbump/README.html) |
| 使用指南 | 单包、Monorepo、CI 用法 | [01 快速上手](/projects/rbump/guide/01-getting-started.html) |
| 参考手册 | 升级类型、选项、配置文件 | [01 命令与配置参考](/projects/rbump/reference/01-cli-and-config.html) |
| 部署运维 | 安装、发布与验证 | [01 安装与验证](/projects/rbump/deploy/01-install-and-verify.html) |
| 开发维护 | 架构、安全、排障 | [01 架构与安全](/projects/rbump/dev/01-architecture.html) |

## 注意事项

::: tip 版本口径
版本号以 Cargo.toml 为准（当前 `0.1.2`）；这是工具自身版本，与被管理的目标项目版本无关。
:::

---
layout: DocLayout
sidebar: false
title: '安装与验证'
tagline: 'cargo install、发版产物与验证命令'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 是 CLI 工具，安装后放入 PATH 即可使用；需要 Rust 工具链与系统 git CLI。

## 核心特性

- release 构建已开 LTO + strip，产物精简
- 跨平台：Windows / Linux / macOS

## 快速上手

### 安装

```bash
cargo install --path .          # 装入 PATH，直接使用 rbump 命令
cargo build --release           # 或取产物 target/release/rbump(.exe)
```

### Dry-run 预览

发版前先用 `-d` 预览将执行的版本变化 / tag / commit / push / publish，确认无误再落盘：

```bash
rbump all minor -d
```

## 验证命令

```bash
cargo test              # 集成测试需要系统 git
cargo clippy
cargo build --release
```

## 注意事项

::: warning 发版前检查
rbump 默认拒绝在有未提交更改时运行；用 `-u` 可跳过。tag 已存在会拒绝覆盖。
:::

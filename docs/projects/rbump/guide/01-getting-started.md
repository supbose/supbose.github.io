---
layout: DocLayout
sidebar: false
title: '快速上手'
tagline: '单包零配置、Rust 模式、Monorepo、交互式与 CI 用法'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 用于在发布新版本时快速提升版本号、自动提交 Git、打 Tag、推送并生成 CHANGELOG。零 Node.js 依赖，配置只支持 TOML / YAML，可同时处理 Node 与 Rust 项目。

## 核心特性

- 九种升级类型（major / minor / patch / next / pre-* / as-is / conventional）
- 三种运行模式：配置模式、Rust 模式（`-r`）、路径模式
- Git 集成：经系统 git CLI 自动 commit、打 tag、推送
- Dry-run 预览完整渲染将执行的操作，只读不落盘

## 快速上手

```bash
# 安装（需要 Rust 工具链与系统 git）
cargo install --path .          # 装入 PATH
cargo build --release           # 或取产物 target/release/rbump(.exe)

# 单包零配置（默认操作当前目录 package.json）
rbump patch                     # 1.2.3 → 1.2.4
rbump minor / major             # 升小版本 / 大版本
rbump                           # 交互式选择版本类型
rbump --custom 1.5.0            # 指定自定义版本号

# Rust 项目 / 路径模式
rbump -r patch                  # 当前目录 Cargo.toml 升补丁版
rbump ./backend -r -d           # 对指定目录的 Rust 项目 dry-run
rbump ./packages/my-pkg patch   # 路径模式：升级指定目录的 package.json

# Monorepo（根目录放 .rbump.config.toml）
rbump cli patch                 # 更新指定包
rbump all minor                 # 批量更新所有包
rbump all                       # 逐包交互式选择
rbump --show-config             # 查看合并后的最终配置
```

## 配置

配置文件按优先级查找：环境变量 `RBUMP_CONFIG` → 项目根目录 `.rbump.config.toml` / `.yaml` / `.yml` → 内置默认。详见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。

## 注意事项

::: warning 非交互环境
stdin 非 TTY 时：未显式传版本类型会直接报错（不会挂起等输入）；存在未提交更改时默认中止，需显式加 `-u`。
:::

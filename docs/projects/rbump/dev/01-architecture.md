---
layout: DocLayout
sidebar: false
title: '架构与安全'
tagline: '源码分层、双生态 Provider、发布白名单与路径安全'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 是单一 crate（`src/main.rs` + `src/lib.rs`），源码分层清晰，替换原 TS 版实现。

## 核心特性

### 源码分层

- `cli`：参数解析与交互
- `config`：TOML / YAML 加载与校验
- `core`：版本管理 / Git / CHANGELOG / 双生态 Provider
- `utils`：路径 / 安全 / semver / 日志

### 双生态 Provider

- Node：serde_json 读写 package.json
- Rust：toml_edit 保格式写回 Cargo.toml（保留注释与排版，不做正则替换）

### Git 集成

经系统 git CLI（不引入 libgit2）自动 commit、打 tag、推送；tag 已存在时检测报错。CHANGELOG 支持 conventional commit 解析、emoji 分组、Keep-a-Changelog / 默认双格式检测，按远端类型（GitHub / Gitee / GitLab / cnb 等）生成 commit 链接。

### 安全检查

- 包路径不得越出项目根目录
- 发布命令走白名单（仅 `pnpm/npm/cargo/yarn/bun publish` 开头，拒绝 `;` `|` 反引号 `$` `&&` 等注入字符）
- 脏工作区默认要求确认

## 技术栈

Rust edition 2021，serde_json / toml_edit / semver / git CLI；完整版本见[依赖页](/projects/rbump/deps.html)。

## 注意事项

::: tip 参数解析修正
单个位置参数是版本类型时（如 `rbump patch`）自动识别为类型而非包名，修正了原 TS 版的误判差异。
:::

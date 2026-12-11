---
layout: DocLayout
sidebar: false
title: '命令与配置参考'
tagline: '九种升级类型、全部选项与 .rbump.config 字段'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本文是 rbump 的命令与配置参考。

## 核心特性

### 九种升级类型

`major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional`。其中 conventional 按提交信息自动推断升级幅度。

### 选项一览

<div class="kbd-table-wrap">

| 选项 | 说明 |
| --- | --- |
| `-d, --dry-run` | 预览模式，不落盘（脏工作区仅警告不阻断） |
| `-n, --no-commit` / `-p, --no-push` | 禁用自动提交 / 推送 |
| `--no-tag` / `--tag-prefix <前缀>` | 禁用打 tag / 覆盖 tag 前缀 |
| `--no-changelog` | 跳过 CHANGELOG 生成 |
| `--custom <版本>` | 指定自定义版本号（等价 as-is + 目标版本） |
| `-P, --publish` | 更新后按白名单命令发布 |
| `-u, --allow-uncommitted` | 容忍未提交更改 |
| `-c, --show-config` | 打印当前加载的完整配置 |
| `-r, --rust` | Rust 项目模式（更新 Cargo.toml） |
| `-v, --verbose` | 详细输出 |

</div>

## 配置文件

按优先级查找：环境变量 `RBUMP_CONFIG` 显式指定 → 项目根目录 `.rbump.config.toml` / `.rbump.config.yaml` / `.rbump.config.yml` → 均不存在则用内置默认（`default = package.json`）。明确不支持 JS 生态配置格式。

```toml
[packagePaths]                 # 包名 → 版本文件路径（保持声明顺序）
default = "package.json"
cli = "packages/cli/package.json"
core = "packages/core/package.json"

[defaults]                     # 默认行为（可被 CLI 覆盖）
releaseType = "patch"
dryRun = false
publish = false
allowUncommitted = false

[git]
commitMessage = "chore: bump version to {{newVersion}}"
autoCommit = true
push = true
tag = true
tagPrefix = "v"
changelog = true
commitPath = "/commit/"

[publish]
command = "pnpm publish --access public --no-git-checks"
skipChecks = true
```

## 双生态处理

- **Node 项目**：读写 `package.json`（serde_json）
- **Rust 项目**：用 `toml_edit` 保格式写回 `Cargo.toml`，保留注释与排版，不做正则替换

## 注意事项

::: tip Tag 命名
单包为 `{tagPrefix}{ver}`；Monorepo 逐包为 `{name}@{ver}`。tag 已存在时检测报错、不覆盖。
:::

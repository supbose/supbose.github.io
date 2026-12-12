---
layout: DocLayout
sidebar: false
title: '命令与配置参考'
tagline: 'CLI 全参数、配置三段全字段表、九种版本类型规则与发布安全'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust 1.75+ / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本篇是 rbump 的精确查阅手册：命令形态与全部选项、配置文件的查找规则与字段全表、双生态处理、版本类型规则与安全边界。事实口径——CLI 取 `src/cli/args.rs` 与 `rbump --help`，配置字段取 `docs/GETTING-STARTED.md` 第 7 节与 `docs/DEVELOPMENT.md` 第 4 节。用法示例见[快速上手](/projects/rbump/guide/01-getting-started.html)。

## 核心特性

### 命令形态

```text
rbump [PACKAGE|PATH] [TYPE] [选项]
```

**位置参数：**

| 参数 | 说明 |
| --- | --- |
| `PACKAGE` | 配置里声明的包名（如 `cli`）、`all`、或项目目录路径（如 `./packages/x`） |
| `TYPE` | 版本升级类型（见下方九种）；也可作为唯一位置参数，如 `rbump patch` 操作 default 包 |

**选项（全表）：**

| 选项 | 短参 | 说明 |
| --- | --- | --- |
| `--dry-run` | `-d` | 预览模式，不落盘、不提交、不推送 |
| `--verbose` | `-v` | 详细（debug）输出 |
| `--no-commit` | `-n` | 禁用自动 git 提交 |
| `--no-push` | `-p` | 禁用自动推送 |
| `--no-tag` | — | 不打 tag |
| `--tag-prefix <PREFIX>` | — | 覆盖 default 包 tag 前缀（默认 `v`） |
| `--no-changelog` | — | 不生成 / 更新 CHANGELOG |
| `--custom <VERSION>` | — | 指定精确版本号（等同 `as-is`） |
| `--allow-uncommitted` | `-u` | 容忍脏工作区继续操作 |
| `--publish` | `-P` | 更新后执行发布命令（见 `[publish].command`） |
| `--show-config` | `-c` | 打印当前合并后的配置并退出 |
| `--rust` | `-r` | Rust 项目模式，操作 `Cargo.toml` |
| `--version` | `-V` | 显示版本号 |
| `--help` | `-h` | 显示帮助 |

### 九种版本升级类型

预发布标识统一为 `beta`。以当前 `1.2.3` 为例：

| 类型 | 规则 | 结果 |
| --- | --- | --- |
| `major` | 主版本 +1，低位清零 | `2.0.0` |
| `minor` | 次版本 +1，patch 清零 | `1.3.0` |
| `patch` | patch +1 | `1.2.4` |
| `next` | 等同 patch | `1.2.4` |
| `pre-patch` | 预发布号 +1 或 patch+1 加 `-beta.0` | `1.2.4-beta.0` / `1.2.3-beta.0`→`-beta.1` |
| `pre-minor` | 预发布号 +1 或 minor+1 加 `-beta.0` | `1.3.0-beta.0` |
| `pre-major` | 预发布号 +1 或 major+1 加 `-beta.0` | `2.0.0-beta.0` |
| `as-is` | 保持不变（配合 `--custom` 写死） | 不变 |
| `conventional` | patch +1，并解析 conventional commits 产出分组 CHANGELOG | `1.2.4` |

版本解析宽松：容忍前导 `v`、缺省 patch 位（`1.2` → `1.2.0`）。

## 配置文件

### 查找规则

按以下顺序，找到第一个即停止：

1. 环境变量 `RBUMP_CONFIG` 指向的文件（相对路径基于当前目录，也支持绝对路径）；
2. 当前工作目录的 `.rbump.config.toml`；
3. 当前工作目录的 `.rbump.config.yaml`；
4. 当前工作目录的 `.rbump.config.yml`；
5. 都找不到 → 内置默认配置（`packagePaths.default = "package.json"`，其余按下表默认值）。

**明确不支持** `package.json`、`.rbump.config.ts / .js / .json` 等 JS 生态格式作为 rbump 自身配置——这是与原 TS 版的关键差异。注意配置里写的 `package.json` / `Cargo.toml` 是**被操作对象**，不是 rbump 的配置格式。

### 字段全表

配置分四段，字段均为 camelCase：

**[packagePaths]** —— 声明要管理的包：

| 键 | 含义 | 默认 |
| --- | --- | --- |
| `<包名>` | 包名 → 相对项目根目录的清单文件路径 | `default = "package.json"` |

键名 `default` 有特殊含义：代表根目录主包，CHANGELOG / tag 前缀逻辑以它为基准；声明顺序会被保留，`all` 按此顺序处理。

**[git]** —— 版本发布时的 git 行为：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `autoCommit` | bool | `true` | 更新后自动 `git commit` |
| `push` | bool | `true` | commit 后自动 `git push` |
| `tag` | bool | `true` | 是否打 tag |
| `tagPrefix` | string | `"v"` | default 包 tag 前缀，如 `v1.2.3` |
| `changelog` | bool | `true` | 是否生成 / 更新 `CHANGELOG.md` |
| `commitMessage` | string | `"chore: bump version to {{newVersion}}"` | 提交信息模板，`{{newVersion}}` 被替换 |
| `commitPath` | string | 空（自动推断） | 生成 commit 链接时拼到仓库 URL 后的路径 |

**[publish]** —— 发布命令：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `command` | string | Node: `pnpm publish --access public --no-git-checks`；Rust: `cargo publish` | 加 `-P` 时执行 |
| `skipChecks` | bool | `true` | 是否跳过发布前检查 |

**[defaults]** —— 把常用选项写死进配置：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `releaseType` | string | `patch` | 不传类型时的默认升级类型 |
| `dryRun` | bool | `false` | 默认开启预览 |
| `verbose` | bool | `false` | 默认详细输出 |
| `allowUncommitted` | bool | `false` | 默认容忍脏工作区 |
| `publish` | bool | `false` | 默认发布 |

用 `rbump --show-config` 打印合并后的实际配置，确认加载的是哪份文件与各字段终值。

## 配置

### 双生态处理

| 维度 | Node 项目 | Rust 项目 |
| --- | --- | --- |
| 清单文件 | `package.json` | `Cargo.toml` |
| 写回方式 | `serde_json::to_string_pretty`（2 空格） | `toml_edit`（保留注释 / 空行 / 格式，只改 `[package] version`） |
| 启用方式 | 默认 | 加 `-r/--rust` |
| tag 命名 | `v{version}` | `{package-name}@{version}` |
| 默认发布命令 | `pnpm publish --access public --no-git-checks` | `cargo publish` |

### CHANGELOG 与 commit 链接

- `conventional` 类型解析最近的 conventional commits，按 emoji 分组生成 CHANGELOG。
- 检测 keepachangelog / conventional 两种既有格式并增量插入。
- commit 链接支持 GitHub / GitLab / Bitbucket / Gitee / Coding 五平台，`commitPath` 一般自动推断可省略。

### 安全边界

- **路径越界校验**：清单文件路径不得超出项目根目录，防止配置被篡改后写坏系统文件。
- **发布命令白名单**：`[publish].command` 受白名单约束，不是任意 shell 命令。
- **脏工作区**：默认要求干净；交互模式确认、非交互环境直接中止（退出码 1）；`-u` 可显式豁免，dry-run 仅警告。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 配置字段没生效 | 是否写成 snake_case | 配置字段须 camelCase（`tagPrefix`、`autoCommit`），CLI 才是 kebab-case |
| tag 名不是 `v` 开头 | 是否 Rust 模式 | Rust 模式用 `<包名>@<版本>`，不走 `tagPrefix` |
| `--custom` 与类型同时传 | 是否混用 | `--custom` 等同 `as-is`，单独使用写死版本 |

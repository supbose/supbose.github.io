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
version: ''
platform: 'Windows / Linux / macOS'
type: 命令行工具
stack: Rust
---

## 介绍

rbump 是一款版本号升级命令行工具（crate `rbump` v0.1.2，edition 2021，MIT 协议），用于在发布新版本时快速提升版本号、自动提交 Git、打 Tag、推送，并生成 CHANGELOG。它是原 TS 版版本管理工具的独立 Rust 重写：**零 Node.js 依赖**——不依赖 npm、不引入任何 JS 运行时，配置只支持 TOML / YAML 两种格式，但可同时处理 Node 项目的 `package.json` 与 Rust 项目的 `Cargo.toml`。

单一构建单元：一个 crate 产出一个 `rbump` 可执行文件（`[[bin]]` 指向 `src/main.rs`，另有同名 `src/lib.rs` 供集成测试复用）。源码分层为 `cli`（参数解析与交互）、`config`（TOML/YAML 加载与校验）、`core`（版本管理 / Git / CHANGELOG / 双生态 Provider）、`utils`（路径 / 安全 / semver / 日志）。

## 核心特性

- **九种升级类型** — `major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional`，其中 conventional 按提交信息自动推断升级幅度
- **双生态支持** — Node 项目读写 `package.json`（serde_json）；Rust 项目用 `toml_edit` 保格式写回 `Cargo.toml`，保留注释与排版，不做正则替换
- **三种运行模式** — 配置模式（读 `.rbump.config.toml`，支持 Monorepo 多包与 `all` 批量）、Rust 模式（`-r`，零配置直改 Cargo.toml）、路径模式（首参为目录时直接对该目录执行）
- **Git 集成** — 经系统 git CLI（不引入 libgit2）自动 commit、打 tag（单包 `{tagPrefix}{ver}`，Monorepo 逐包 `{name}@{ver}`）、推送；tag 已存在时检测报错
- **CHANGELOG 生成** — conventional commit 解析、emoji 分组（🚀 🩹 🔥 ♻️ 📝 💄 🔧 📦 👷 ✅ ⏪ 💥）、Keep-a-Changelog / 默认双格式检测、按远端类型（GitHub / Gitee / GitLab / cnb 等）生成 commit 链接
- **安全检查** — 包路径不得越出项目根目录；发布命令走白名单（仅 `pnpm/npm/cargo/yarn/bun publish` 开头，拒绝 `;` `|` 反引号 `$` `&&` 等注入字符）；脏工作区默认要求确认
- **Dry-run 预览** — `-d` 完整渲染将执行的版本变化 / tag / commit / push / publish，只读不落盘
- **智能参数解析** — 单个位置参数是版本类型时（如 `rbump patch`）自动识别为类型而非包名，修正了原 TS 版的误判差异

## 使用场景

- 单包或 Monorepo 项目的版本发布流程自动化（改版本 → CHANGELOG → commit → tag → push 一条命令）
- 没有 Node.js 环境、但希望保留原有版本管理习惯的机器
- 同时维护 `package.json` 与 `Cargo.toml` 项目的混合工程
- 发版前用 Dry-run 预览将要执行的操作、确认无误再落盘

## 快速上手

```bash
# 安装（需要 Rust 工具链与系统 git）
cargo install --path .          # 装入 PATH，直接使用 rbump 命令
cargo build --release           # 或取产物 target/release/rbump(.exe)（release 已开 LTO + strip）

# 单包零配置（默认操作当前目录 package.json）
rbump patch                     # 1.2.3 → 1.2.4
rbump minor / major             # 升小版本 / 大版本
rbump                           # 交互式选择版本类型
rbump --custom 1.5.0            # 指定自定义版本号

# Rust 项目 / 路径模式
rbump -r patch                  # 当前目录 Cargo.toml 升补丁版
rbump ./backend -r -d           # 对指定目录的 Rust 项目 dry-run
rbump ./packages/my-pkg patch   # 路径模式：直接升级指定目录的 package.json

# Monorepo（根目录放 .rbump.config.toml）
rbump cli patch                 # 更新指定包
rbump all minor                 # 批量更新所有包
rbump all                       # 逐包交互式选择
rbump --show-config             # 查看合并后的最终配置
```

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

## 配置

配置文件按优先级查找：环境变量 `RBUMP_CONFIG` 显式指定 → 项目根目录 `.rbump.config.toml` / `.rbump.config.yaml` / `.rbump.config.yml` → 均不存在则用内置默认（`default = package.json`）。明确不支持 JS 生态配置格式（`.rbump.config.ts` 等不被识别）。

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
commitMessage = "chore: bump version to {{newVersion}}"   # 默认值
autoCommit = true
push = true
tag = true
tagPrefix = "v"
changelog = true
commitPath = "/commit/"        # 可选，覆盖按远端类型自动推断的 commit 链接路径

[publish]
command = "pnpm publish --access public --no-git-checks"  # 默认：Node 用 pnpm、Rust 用 cargo publish
skipChecks = true
```

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/rbump/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>零配置时默认操作哪个文件？</h4>
    <p>默认操作当前目录的 <code>package.json</code>；含 Cargo.toml 的目录要加 <code>-r</code> 显式指定 Rust 项目模式，否则会因找不到 package.json 报错。</p>
  </div>
  <div class="faq-item">
    <h4>与原 TS 版有哪些差异？</h4>
    <p>配置仅支持 TOML / YAML；Cargo.toml 改用 toml_edit 写回；<code>rbump patch</code> 自动识别为类型、操作 default 包；dry-run 遇脏工作区仅警告（只读不落盘）。</p>
  </div>
  <div class="faq-item">
    <h4>非交互环境（CI）怎么跑？</h4>
    <p>stdin 非 TTY 时：未显式传版本类型会直接报错（不会挂起等输入）；存在未提交更改时默认中止，需显式加 <code>-u</code>。</p>
  </div>
  <div class="faq-item">
    <h4>如何验证与排错？</h4>
    <p><code>cargo test</code>（集成测试需要系统 git）、<code>cargo clippy</code>、<code>cargo build --release</code>；行为细节以仓库 docs/ 下文档与源码为准。</p>
  </div>
</div>

<p class="tip tip-rbump">⚠️ 发布命令走白名单（仅 pnpm / npm / cargo / yarn / bun publish 开头且不含注入字符），包路径不得越出项目根目录，tag 已存在会拒绝覆盖——安全检查默认拒绝在有未提交更改时运行（<code>-u</code> 可跳过）。</p>

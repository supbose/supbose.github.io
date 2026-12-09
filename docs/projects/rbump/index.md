---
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

<ProjectHeader />

## 项目定位

rbump 是一款版本号升级工具（独立 Rust 实现，行为对齐原 TS 版工具），用于在发布新版本时快速提升版本号、自动提交 Git、打 Tag、推送，并生成 CHANGELOG。

整个工具用 Rust 编写，**零 Node.js 依赖**——不依赖 npm、不引入任何 JS 运行时；配置只支持 TOML / YAML 两种格式，可同时处理 Node 项目的 `package.json` 与 Rust 项目的 `Cargo.toml`。

## 背景与目标

本项目是原 TS 版版本管理工具的 Rust 重写，目标是去掉 Node.js 运行时的依赖，让任何装了 Rust 工具链的机器都能原生编译运行，并在行为上与原 TS 版对齐（同时修正了如 `rbump patch` 被误判为包名等差异）。

## 主要功能

- 九种升级类型：major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional
- 双生态：Node 项目（package.json，支持 pnpm / npm 发布）与 Rust 项目（Cargo.toml，toml_edit 保格式写回，支持 cargo publish）
- Monorepo：多包配置、all 批量更新、逐包交互选择
- Git 集成：自动 commit / 打 tag（v{ver} 或 {name}@{ver}）/ 推送，tag 重复检测
- CHANGELOG 生成：conventional commit 解析、emoji 分组、双格式检测与主流平台 commit 链接
- 路径模式：`rbump ./packages/my-pkg minor` 直接指定项目目录
- 安全检查与 Dry-run：路径越界校验、发布命令白名单、脏工作区确认、完整预览不落盘

## 适用场景

- 单包或 Monorepo 项目的版本发布流程自动化
- 需要自动生成 CHANGELOG、打 Git tag 并推送的发布场景
- 没有 Node.js 环境、但希望保留原有版本管理习惯的机器
- 同时维护 package.json 与 Cargo.toml 项目的混合工程
- 发版前用 Dry-run 预览将要执行的操作、确认无误再落盘

## 核心特点

- 纯 Rust、零 Node/npm/JS 运行时依赖；配置仅 TOML / YAML，由 Rust 原生解析
- Cargo.toml 用 toml_edit 写回，保留注释与格式，不做正则替换
- git 操作通过系统 git CLI 完成，不引入 libgit2
- Dry-run 只读预览（脏工作区仅警告，不阻断）；发布命令走白名单
- 配置可用环境变量 RBUMP_CONFIG 显式指定，--show-config 查看合并后的最终配置

## 使用前提

<div class="info-grid">
  <div class="info-item">
    <div class="label">构建依赖</div>
    <div class="value">仅 Rust 工具链 1.75+（rustup）与系统 git；Linux / macOS / Windows 均可编译</div>
  </div>
  <div class="info-item">
    <div class="label">配置格式</div>
    <div class="value">仅识别 .rbump.config.toml / .yaml / .yml；明确不支持 JS 生态配置格式</div>
  </div>
  <div class="info-item">
    <div class="label">安装方式</div>
    <div class="value">cargo install --path . 安装到 PATH，或 cargo build --release 取产物</div>
  </div>
  <div class="info-item">
    <div class="label">前置条件</div>
    <div class="value">默认要求工作区干净；如需容忍未提交更改，加 -u / --allow-uncommitted</div>
  </div>
</div>

## 基本操作步骤

1. 安装：cargo install --path . 或从源码 cargo build --release
2. 单包零配置：在项目根目录执行 rbump patch / minor / major；Rust 项目加 -r 显式指定
3. Monorepo：根目录写 .rbump.config.toml，用 rbump cli patch 更新指定包，或 rbump all minor 批量更新
4. 路径模式：rbump ./packages/my-pkg patch 直接对指定目录执行
5. 执行前用 rbump -d / --dry-run 预览，确认后正式发版

<div class="command-table">
  <div class="cmd-row"><code>rbump patch</code><div>升级补丁版本，如 1.2.3 → 1.2.4（默认操作 package.json，含 Cargo.toml 的目录加 -r）</div></div>
  <div class="cmd-row"><code>rbump minor / major</code><div>升级小版本 / 大版本</div></div>
  <div class="cmd-row"><code>rbump</code><div>交互式选择版本类型</div></div>
  <div class="cmd-row"><code>rbump -d</code><div>Dry-run 预览模式，只显示将要执行的操作，不落盘</div></div>
  <div class="cmd-row"><code>rbump --custom 1.5.0</code><div>指定自定义版本号</div></div>
  <div class="cmd-row"><code>rbump -P / --publish</code><div>更新后按配置的白名单命令发布</div></div>
</div>

## 使用方法与命令参考

rbump 本体即命令行工具，纯 Rust 实现、零 Node 依赖。

**安装**：`cargo build --release` 产出 `target/release/rbump(.exe)`；`cargo install --path .` 装入 PATH 后直接使用 `rbump` 命令。

**单包项目（零配置）**：

```bash
rbump patch          # 升级补丁版本（自动识别 package.json / Cargo.toml）
rbump minor          # 升级小版本
rbump -r patch       # 显式 Rust 项目模式（含 Cargo.toml 的目录建议加 -r）
rbump                # 交互式选择版本类型
```

**Monorepo**：项目根创建 `.rbump.config.toml`（`[packagePaths]` 包路径表、`[git]` tag 前缀 / 推送 / changelog、`[publish]` 发布命令白名单）：

```bash
rbump cli patch      # 更新指定包
rbump all minor      # 批量更新所有包
rbump all            # 逐包交互式选择
rbump --show-config  # 查看合并后的配置
```

**路径模式**：`rbump ./packages/my-pkg patch`、`rbump ./backend -r minor`。

**常用选项**：

| 选项 | 说明 |
| --- | --- |
| `-d, --dry-run` | 预览模式，不落盘 |
| `-n, --no-commit` / `-p, --no-push` | 禁用自动提交 / 推送 |
| `--no-tag` / `--no-changelog` | 禁用打 tag / CHANGELOG |
| `--custom 1.2.3` | 指定自定义版本号 |
| `-P, --publish` | 更新后发布 |
| `-u, --allow-uncommitted` | 容忍脏工作区 |
| `-v, --verbose` | 详细输出 |

九种升级类型：`major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional`；Git 自动 commit + tag（`v{ver}` 或 `{name}@{ver}`）+ 推送，CHANGELOG 按 conventional commit 解析并分组。

### 配置模板（.rbump.config.toml）

```toml
[packagePaths]
default = "package.json"
cli = "packages/cli/package.json"
core = "packages/core/package.json"

[git]
tagPrefix = "v"        # monorepo 逐包 tag 为 {name}@{ver}
push = true
changelog = true

[publish]
command = "pnpm publish --access public --no-git-checks"
```

### 典型工作流示例

```bash
rbump -d patch                 # 先 dry-run 预览将做的 commit/tag/发布
rbump patch                    # 正式执行：改版本 → commit → tag v1.2.4 → push → 生成 CHANGELOG
rbump all minor                # Monorepo 全量升小版本
rbump --show-config            # 排查配置合并结果
```

## 典型应用示例

场景一（Monorepo 发版）：在根目录配置 [packagePaths]（default / cli / lib）、[git]（tagPrefix = "v"、push = true、changelog = true）与 [publish] 命令，先执行 `rbump all minor -d` 预览，确认后执行 `rbump all minor`：批量升级版本、按 conventional commit 生成 CHANGELOG、自动 commit、打 v 标签并推送。

场景二（单包 RUST 项目）：在含 Cargo.toml 的目录执行 `rbump -r patch`，toml_edit 会在保留原格式与注释的前提下写回版本号。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>零配置时默认操作哪个文件？</h4>
    <p>默认操作当前目录的 package.json；含 Cargo.toml 的目录要加 -r 显式指定 Rust 项目模式。完整选项见 rbump --help。</p>
  </div>
  <div class="faq-item">
    <h4>与原 TS 版有哪些差异？</h4>
    <p>配置仅支持 TOML / YAML；Cargo.toml 改用 toml_edit 写回；rbump patch 自动识别为类型、操作 default 包；dry-run 遇脏工作区仅警告（只读不落盘）。</p>
  </div>
  <div class="faq-item">
    <h4>如何验证与排错？</h4>
    <p>用 cargo test（集成测试需要系统 git）、cargo clippy（当前 0 警告）、cargo build --release 验证；新环境入门见 docs/GETTING-STARTED.md，行为规格见 docs/DEVELOPMENT.md。</p>
  </div>
</div>

<p class="tip tip-rbump">⚠️ 安全检查默认拒绝在有未提交更改时运行（-u 可跳过），并校验路径不越出项目目录、不覆盖已存在的 Git tag；发布命令走白名单，避免执行任意命令。</p>

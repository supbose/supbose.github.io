---
layout: DocLayout
sidebar: false
title: '安装与验证'
tagline: '分平台装 Rust 与 git、源码构建、三种安装方式、验证命令与卸载'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本篇面向一台可能全新的机器，讲如何从零把 rbump 装好并验证。rbump 运行时只需系统 git，编译时需要 Rust 工具链；不需要 Node.js / npm，也不需要 C/C++ 编译器（全部依赖为纯 Rust crate，无 openssl / sqlite 等 C 绑定；Windows 的 MSVC 链接器是编译期的链接工具，不属于第三方 C 库）。装好后产物是单一原生二进制，发布配置开启 `lto = true` 与 `strip = true`，体积约 3 MB。

## 核心特性

- 跨平台一致：Linux / macOS / Windows 10+ 都能编译运行，产物是单一原生二进制。
- 无 C 库依赖：不需要 C/C++ 编译器编译第三方库（Windows 编译仍需 MSVC 链接器提供 `link.exe`）。
- 四种获取方式：crates.io 安装、从源码 cargo 安装、复制二进制、绝对路径调用，任选其一。
- 运行时零工具链：目标机只需系统 git，不需要 Rust。

## 使用场景

- 全新机器从零搭建发版环境。
- CI 缓存敏感、希望构建产物不依赖 Node 生态。
- 目标机不想装 Rust，只放一个预编译二进制。

## 快速上手

### 1. 环境要求（先确认）

| 项 | 要求 | 说明 |
| --- | --- | --- |
| 操作系统 | Linux / macOS / Windows 10+ | 单一原生二进制 |
| Rust 工具链 | rustup stable（建议 ≥ 1.75；Cargo.toml 未设 rust-version，但 1.74+ 实测可编译） | 仅编译时需要；本版把 comfy-table 锁到 7.2.1 以兼容较低 MSRV |
| 系统 git | ≥ 2.x 且在 PATH | commit / tag / commit 历史都外调它 |
| C/C++ 编译器 | 不需要（编译第三方库层面） | 全纯 Rust 依赖；Windows 链接器例外 |
| 磁盘 | 源码 + 首次编译约 300–600 MB | 产物在 `target/`，发布二进制约 3 MB |
| Node.js / npm | 不需要 | 相对原 TS 版的核心优势 |

前提：目标项目须已是 git 仓库（`git init` 或 clone）并使用系统 git。

### 2. 安装 Rust 工具链

Linux：

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source "$HOME/.cargo/env"
rustc --version && cargo --version
```

macOS：同 Linux 脚本，或 `brew install rustup && rustup-init`；首次编译可能需 `xcode-select --install` 安装命令行开发工具。

Windows（PowerShell）：

1. 装 **Visual Studio Build Tools**，勾选「使用 C++ 的桌面开发」提供 MSVC 链接器（`link.exe`），否则 `cargo build` 报 "linker not found"；也可改用 GNU：`rustup toolchain install stable-gnu && rustup default stable-gnu`。
2. 从 <https://rustup.rs> 下载 `rustup-init.exe` 一路回车（默认 MSVC target）。
3. **重新打开**终端（让 cargo 进入 PATH）后验证 `rustc --version` / `cargo --version`。

仅编译 / 运行 rbump 的话，装好链接器 + rustup 即可，不必装完整 Visual Studio IDE。

### 3. 安装系统 git

```bash
# Debian/Ubuntu
sudo apt-get install -y git
# RHEL/Fedora
sudo dnf install -y git
# macOS
brew install git
# Windows：从 https://git-scm.com 安装，保持默认（加入 PATH）
```

验证：`git --version`。

### 4. 获取 rbump

crates.io 发布版（无需克隆源码）：

```bash
cargo install rbump
# 更新到最新版：cargo install rbump --force
```

从源码构建：

```bash
git clone https://cnb.cool/mznjs/rust/rbump.git rbump
cd rbump
cargo build --release
```

首次编译联网下载依赖（clap / serde / toml / comfy-table / indicatif / sys-locale 等）通常 1–3 分钟；`sys-locale` 为 0.1.13 新增的纯 Rust 依赖，用于双语自动检测。产物：

- Linux / macOS：`target/release/rbump`
- Windows：`target/release/rbump.exe`

离线环境可先 `cargo vendor` 或配私有 crates 镜像再构建。`Cargo.toml` 的 `include` 列表已声明 crates.io 发布时打包的文件（src / tests / docs / README / CHANGELOG / Cargo.lock / LICENSE / 三个默认配置文件），新增根目录文件需同步补进该列表。

### 5. 安装到 PATH（三选一）

方式 A（推荐）——cargo 安装：

```bash
cargo install --path .
# 命令进入 ~/.cargo/bin（Windows: %USERPROFILE%\.cargo\bin），该目录须在 PATH
```

方式 B——复制二进制：

```bash
sudo cp target/release/rbump /usr/local/bin/          # Linux/macOS
# Windows（管理员 PowerShell）：copy target\release\rbump.exe C:\Windows\System32\
# 也可复制到任意已在 PATH 中的目录
```

方式 C——绝对路径调用，不污染 PATH：

```bash
/path/to/rbump/target/release/rbump --version
```

## 验证

```bash
rbump --version    # 输出 rbump 0.1.13
rbump --help       # 列出全部选项（含 after_help 中的用法示例）
```

在目标项目做一次只读冒烟：

```bash
cd <你的项目根目录>   # 须为 git 仓库
rbump --show-config  # 确认加载的配置与合并值
rbump patch --dry-run # 预览不落盘；确认能解析版本、列出 tag / CHANGELOG 计划
rbump -l en --show-config  # 确认「输出语言」行（0.1.13 起，默认自动检测）
```

`--show-config` 打印配置文件路径、输出语言、每个包路径、各字段终值和按生态显示的发布命令；`--dry-run` 用表格打印每个包的旧/新版本、tag、CHANGELOG 计划及 commit/push/publish 开关，二者都不落盘，是上线前的安全预检组合。输出语言可用 `--lang` / `-L` / `-l` 临时指定，详见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。

## 卸载

- `cargo install` 装的：`cargo uninstall rbump`。
- 手动复制的：删掉对应 `rbump` / `rbump.exe`。
- 源码与产物：删掉 rbump 目录（含 `target/`）。配置 `.rbump.config.*` 在你的项目里，按需保留。

## 注意事项

::: tip 只需要用、不需要编译
可跳过所有 Rust 工具链步骤，直接 `cargo install rbump` 或拿目标平台的预编译二进制放到 PATH 即可；rbump 运行时不依赖 Rust。
:::

::: warning Windows 链接器
Windows 上 `cargo build` 报 "linker `link.exe` not found" 是因为没装 MSVC 链接器，装 Visual Studio Build Tools 勾选「使用 C++ 的桌面开发」或改用 GNU target。这是编译期链接工具问题，与「不需要 C 库依赖」不矛盾。
:::

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| `rbump: command not found` | `~/.cargo/bin` 是否在 PATH | 确认 PATH 含 cargo bin 目录，或用绝对路径调用 |
| `--version` 显示旧版本 | 是否装了多个 rbump | crates.io 版用 `cargo install rbump --force` 更新；源码版重新安装 |
| dry-run 也报命令找不到 | 系统 git 是否在 PATH | 装 git 并确保 `git --version` 可用（rbump 运行时外调它） |

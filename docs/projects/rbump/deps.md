---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: 'rbump（版本管理）第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
---

本页清单逐库核实：版本逐字取自 `Cargo.lock`（`Cargo.toml` 只声明约束，例如 `comfy-table = "=7.2.1"` 为精确锁定），协议为 SPDX 标识，双许可写作 `MIT OR Apache-2.0`。rbump 只有一个构建单元（`[[bin]] rbump`，无 workspace、无子 crate），故直接按「直接依赖 / 关键传递依赖」两层组织；git 操作通过系统 `git` 命令完成，不引入 libgit2，无本地 / 路径依赖。

## 直接依赖（`Cargo.toml`，版本为 Cargo.lock 解析值）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| anyhow | 1.0.104 | MIT OR Apache-2.0 | 错误上下文与传播，`main` 返回 `ExitCode` 前的统一错误类型 |
| chrono | 0.4.45 | MIT OR Apache-2.0 | CHANGELOG 条目的当天日期（`Local::now()` 格式化 `YYYY-MM-DD`） |
| clap | 4.6.6 | MIT OR Apache-2.0 | 命令行解析 + derive 宏，生成 `--help` 与 `after_help` 用法示例 |
| comfy-table | 7.2.1 | MIT OR Apache-2.0 | dry-run 预览与 `--show-config` 的 UTF8  condensed 表格渲染；精确锁定 `=7.2.1`（降级以兼容较低 MSRV） |
| console | 0.15.11 | MIT | 终端着色与 `NO_COLOR` / `CLICOLOR=0` 关闭控制（启用 `windows-console-colors` feature） |
| dialoguer | 0.11.0 | MIT | 交互式版本类型选择、逐包选择与脏工作区继续确认 |
| indexmap | 2.14.1 | MIT OR Apache-2.0 | `package_paths` 有序映射，保留 `[packagePaths]` 声明顺序（features: `serde`），保证 `all` 批量按序处理 |
| indicatif | 0.17.11 | MIT OR Apache-2.0 | 批量更新与发布时的进度条 / spinner（`logger::spinner`） |
| regex | 1.13.1 | MIT OR Apache-2.0 | conventional commit 解析、CHANGELOG 格式检测与标题定位 |
| semver | 1.0.28 | MIT OR Apache-2.0 | 版本号 `Version` 解析与比较；递增逻辑由 `utils/semver.rs` 在此之上自实现 |
| sys-locale | 0.3.2 | MIT OR Apache-2.0 | 0.1.13 新增：读取系统首选区域语言（Windows `GetUserPreferredUILanguages` / macOS `CFLocaleCopyPreferredLanguages`），供中英双语自动检测使用 |
| serde | 1.0.229 | MIT OR Apache-2.0 | 配置结构与 `ReleaseType` 的反序列化（features: `derive`） |
| serde_json | 1.0.151 | MIT OR Apache-2.0 | `package.json` 读写，`to_string_pretty` 2 空格写回 |
| serde_yaml | 0.9.34+deprecated | MIT OR Apache-2.0 | `.rbump.config.yaml / .yml` 配置解析（该 crate 已标记为 deprecated，但功能稳定） |
| thiserror | 2.0.20 | MIT OR Apache-2.0 | 错误类型 `#[derive(Error)]` 定义 |
| toml | 0.8.23 | MIT OR Apache-2.0 | `.rbump.config.toml` 配置解析（`Cargo.toml` 声明 `0.8`，锁文件解析为 0.8.23） |
| toml_edit | 0.22.27 | MIT OR Apache-2.0 | `Cargo.toml` 保格式写回（`DocumentMut`，只改 `[package] version`，保留注释与排版） |

> `Cargo.lock` 中同时存在 `thiserror 1.0.69` 与 `2.0.20` 两个版本：直接依赖用 `2`（解析为 2.0.20），1.0.69 是传递引入的旧版本，见下表。

## 关键传递依赖（Cargo.lock）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| clap_builder / clap_derive / clap_lex | 4.6.6 / 4.6.4 / 1.1.0 | MIT OR Apache-2.0 | clap 的运行时解析与派生宏 |
| anstream / anstyle 系列 | 1.0.0 / 1.0.14 | MIT OR Apache-2.0 | clap / console 的终端着色与 ANSI 处理 |
| thiserror | 1.0.69 | MIT OR Apache-2.0 | 传递引入的旧版错误宏（直接依赖已用 2.0.20） |
| shell-words | 1.1.1 | MIT OR Apache-2.0 | （原发布命令拆分实现遗留）命令行按空白拆分执行 |
| winnow / toml_datetime | 0.7.15 / 0.6.11 | winnow: MIT；toml_datetime: MIT OR Apache-2.0 | toml / toml_edit 的解析引擎 |
| unsafe-libyaml | 0.2.11 | MIT | serde_yaml 底层 YAML 解析器 |
| regex-automata / regex-syntax | 0.4.18 / 0.8.11 | MIT OR Apache-2.0 | regex 引擎 |
| iana-time-zone | 0.1.65 | MIT OR Apache-2.0 | chrono 本地时区 |
| libc | 0.2.189 | MIT OR Apache-2.0 | sys-locale 与 console/getrandom 等底层平台调用（sys-locale 唯一直接系统绑定） |
| hashbrown / equivalent | 0.17.1 / 1.0.2 | MIT OR Apache-2.0 | indexmap 底层哈希 |

## 构建配置与许可风险

- **发布配置**：`[profile.release]` 开启 `lto = true` 与 `strip = true`，产物是单一原生二进制（约 3 MB），不引入动态链接依赖。
- **MSRV 兼容**：`comfy-table` 精确锁定 `=7.2.1`（CHANGELOG 中 0.1.6-beta.0 记录了两次降级以兼容 rustc 1.87 / MSRV 构建），升级该版本前需确认目标工具链。
- **deprecated 提醒**：`serde_yaml 0.9.34+deprecated` 已停止维护，但 rbump 仅用它做配置反序列化，功能稳定；若将来替换需保持 YAML 解析行为一致。
- **无 C 绑定**：全部依赖为纯 Rust crate，不含 openssl / sqlite 等需要本机 C 编译器的依赖（Windows 仍需 MSVC 链接器提供 `link.exe`）；0.1.13 新增的 `sys-locale` 同样是纯 Rust，只通过 `libc` 读取系统区域，不引入 Node 或 C 运行时。
- **许可合规**：直接依赖以 MIT / Apache-2.0 双许可或 MIT 为主，均无 Copyleft 传染风险；分发时随附各依赖的许可声明即可。完整许可边界见[开源协议与声明](/projects/rbump/license/PROJECT_NOTICE.html)。

---
title: '第三方依赖'
tagline: 'rbump（版本管理） 第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
---

[← 返回 rbump（版本管理）](/projects/rbump/)

本页清单逐库核实：版本逐字取自 `Cargo.lock`；协议为 SPDX 标识，双许可写作 `MIT OR Apache-2.0`；本地/路径依赖单独标注。

## 直接依赖（`Cargo.toml`，版本为 Cargo.lock 解析值）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| anyhow | 1.0.104 | MIT OR Apache-2.0 | 错误上下文与传播 |
| chrono | 0.4.45 | MIT OR Apache-2.0 | CHANGELOG 日期生成 |
| clap | 4.6.6 | MIT OR Apache-2.0 | 命令行解析（features: `derive`） |
| dialoguer | 0.11.0 | MIT | 交互式版本类型选择与确认 |
| indexmap | 2.14.1 | MIT OR Apache-2.0 | packagePaths 保持配置文件声明顺序（features: `serde`） |
| regex | 1.13.1 | MIT OR Apache-2.0 | conventional commit 解析、CHANGELOG 格式检测 |
| semver | 1.0.28 | MIT OR Apache-2.0 | 版本号解析与升级运算 |
| serde | 1.0.229 | MIT OR Apache-2.0 | 配置反序列化（features: `derive`） |
| serde_json | 1.0.151 | MIT OR Apache-2.0 | package.json 读写 |
| serde_yaml | 0.9.34+deprecated | MIT OR Apache-2.0 | YAML 配置解析 |
| thiserror | 2.0.20 | MIT OR Apache-2.0 | 错误类型定义 |
| toml | 0.8.23 | MIT OR Apache-2.0 | TOML 配置解析 |
| toml_edit | 0.22.27 | MIT OR Apache-2.0 | Cargo.toml 保格式写回 |

## 关键传递依赖（Cargo.lock）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| clap_builder / clap_derive / clap_lex | 4.6.6 / 4.6.4 / 1.1.0 | MIT OR Apache-2.0 | clap 运行时与派生宏 |
| anstream / anstyle 系列 | 1.0.0 / 1.0.14 | MIT OR Apache-2.0 | 终端着色与 ANSI 处理 |
| console | 0.15.11 | MIT | dialoguer 的终端输入输出 |
| shell-words | 1.1.1 | MIT OR Apache-2.0 | 发布命令拆分执行 |
| winnow / toml_datetime | 0.7.15 / 0.6.11 | winnow: MIT；toml_datetime: MIT OR Apache-2.0 | toml / toml_edit 的解析引擎 |
| unsafe-libyaml | 0.2.11 | MIT | serde_yaml 底层解析器 |
| regex-automata / regex-syntax | 0.4.18 / 0.8.11 | MIT OR Apache-2.0 | regex 引擎 |
| iana-time-zone | 0.1.65 | MIT OR Apache-2.0 | chrono 本地时区 |
| hashbrown / equivalent | 0.17.1 / 1.0.2 | MIT OR Apache-2.0 | indexmap 底层哈希 |

无本地 / 路径依赖；git 操作通过系统 `git` 命令完成，不引入 libgit2。

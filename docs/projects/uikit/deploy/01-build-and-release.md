---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: '库自身验证命令、按需 feature 检查、下游集成清单与发布包内容'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 是纯 library crate，不涉及服务端部署；「构建与发布」指库自身的验证、下游集成检查与发布包内容。本篇把发布前要跑的每条命令、检查点、产物清单和许可注意都列全。验证基线为 2026-11-22（工具链 `rustc / cargo 1.99.1`）。

## 核心特性

- 无可执行文件与演示程序；`fontgen/` 是图标字体生成工具，已在 `Cargo.toml` 中 `exclude`，不进发布包。
- 发布包仅含 crate 源码与内嵌字体资源；渲染后端由宿主决定。
- 集成测试要求 `full` feature，关闭默认 feature 时 Cargo 自动跳过，不算漏测。

## 使用场景

- **发版前自检**：在 `ui-kit` 仓库根目录跑完整验证命令。
- **按需 feature 场景**：验证业务实际启用的 feature 组合能编译。
- **下游升级集成**：升级依赖版本后确认字体 / 主题安装与 feature 声明仍正确。

## 快速上手

### 库自身验证（在 ui-kit 仓库根目录）

```bash
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings          # 0 告警为准
cargo test                                        # 集成测试要求 full feature
cargo check --lib --no-default-features            # 最小编译
cargo check --lib --no-default-features --features foundation,basic   # 分组子集
cargo check --lib --no-default-features --features button            # 单 feature
```

基线结果：`cargo fmt` 通过；`clippy --all-targets -- -D warnings` 通过、0 告警；`cargo test` 库 231 passed / 1 ignored、集成 9 passed、doctest 5 passed / 23 ignored；`cargo check --lib --no-default-features`（含 `foundation,basic` 子集）通过；`cargo package --allow-dirty --no-verify` 得到 88 文件 5.9MiB。

### 下游集成检查（在下游项目根目录）

按顺序确认每一项：

1. 工具链 ≥ 1.99.1，egui / egui_extras 与库一致为 0.37，避免两套 egui 类型。
2. `kit::fonts::install`（或 `install_embedded`）与 `kit::install` 在创建 `Context` 的闭包里**各调用一次**。
3. 用到 PUA 图标时另外调用了 `kit::font_icon::install`。
4. 若关闭默认 feature，确认所需组件 feature 均已声明（内部依赖自动补齐）。
5. 宿主已声明 egui 渲染后端（eframe glow / wgpu 等）——本库不含 eframe。
6. `App::ui` 里 `CentralPanel` 放在最后；需要 ctx 时先 clone。
7. `cargo check` 通过，运行时冒烟：按钮可点、输入可键入、页签切换、Toast 可弹。

### 打包检查

```bash
cargo package --allow-dirty --no-verify    # 查看发布包内容与体积
```

## 配置

发布相关项均在 `Cargo.toml`：

| 项 | 值 | 说明 |
| --- | --- | --- |
| version | 0.0.3 | 发版时同步 `Cargo.toml` 与 `Cargo.lock` |
| edition / rust-version | 2024 / 1.99.1 | 决定最低工具链 |
| release profile | `opt-level=3`、`lto=fat`、`codegen-units=1` | 发布构建追求体积 / 性能 |
| exclude | `fontgen/` | 字体生成工具不进包 |
| 集成测试 | `required-features=["full"]` | 非 full 组合下自动跳过 |

## feature 组合的构建矩阵

发布前要验证的不只是 `full`，还有按需组合能否编译——因为使用者会关默认 feature：

| 组合 | 命令 | 验证点 |
| --- | --- | --- |
| 默认 full | `cargo check` / `cargo test` | 全组件、集成测试全跑 |
| 仅 theme | `cargo check --no-default-features --features theme` | 主题模块独立可用 |
| 单组件 | `cargo check --no-default-features --features <component>` | 内部依赖自动补齐 |
| 空 feature | `cargo check --no-default-features` | 至少 theme + install 可用 |

常见失败：集成测试在非 full 组合下"没跑"是正常的（`required-features=["full"]` 豁免），别误判为构建失败；真正要盯的是"找不到组件模块"——那是 feature 没声明。

## MSRV 与工具链锁定

`Cargo.toml` 声明 `rust-version = "1.99.1"`、edition 2024。CI 与本地都要满足，否则 egui 0.37 的 skrifa/harfrust 字体栈编译失败。发版前先 `rustc --version` 核对；CI 镜像旧于这个版本要先升。

## 许可文件的发布完整性

`assets/font/LICENSE.txt`（HarmonyOS Sans SC 华为自定义协议）必须随包保留——协议要求保留版权声明与协议全文。打包脚本的产物清单里要包含这个文件，且 README 里要有"显著声明"（本项目由 dev/02-known-limits 的 FAQ 承担）。漏带许可文件是合规风险，不是单纯的文件缺失。

## 注意事项

::: warning 字体许可
内嵌 HarmonyOS Sans SC 为华为自定义协议，随软件嵌入 / 再分发需保留版权声明与协议全文、不得修改或单独销售，且授权可被撤销；商用前评估合规风险。协议全文见 `assets/font/LICENSE.txt`，详见[已知边界与 FAQ](/projects/uikit/dev/02-known-limits.html)。
:::

`ui-kit.zip` 为仓库内的历史发布归档，不是构建产物；发版以 `cargo package` 结果为准。

---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: '库自身验证命令、集成检查与发布包内容'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 是纯 library crate，不涉及服务端部署；「构建与发布」指库自身的验证、下游集成检查与发布包内容。

## 核心特性

- 无可执行文件与演示程序；`fontgen/` 是图标生成工具，已 exclude 不进发布包
- 发布包仅含 crate 源码；渲染后端由宿主决定

## 快速上手

### 库自身验证

```bash
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
cargo test                                        # 集成测试要求 full feature
cargo check --lib --no-default-features --features button   # 单 feature 按需编译验证
```

### 下游集成检查

- 确认 `kit::fonts::install` 与 `kit::install` 在应用启动时各调用一次
- 按需编译时确认所需 feature 均已声明（内部依赖会自动补齐）
- 确认宿主已声明 egui 渲染后端（eframe glow / wgpu 等）

## 发布包内容

- crate 源码（含 `src/`、`assets/` 内嵌字体）
- `LICENSE`、`CHANGELOG.md`、`README.md`
- `ui-kit.zip` 为历史发布归档

`fontgen/` 字体图标生成工具不进发布包。

## 注意事项

::: warning 字体许可
内嵌 HarmonyOS Sans SC 为华为自定义协议，随软件嵌入 / 再分发需保留版权声明与协议全文、不得修改或单独销售；商用前评估合规风险。
:::

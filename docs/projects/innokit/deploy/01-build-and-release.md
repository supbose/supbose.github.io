---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: '重新构建配置台、发布目录布局与安装包排障'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 的 `release/` 目录自包含：配置台 exe + 配置模板 + 随包 Inno Setup 编译器 + 产物目录，拷走即用。改了 `gui-rust/` 源码后需要重新构建配置台。

## 核心特性

- release 目录自包含，目标机器无需 Python / Node / 另装 Inno Setup
- 随包携带 ISCC.exe（最小集约 12 MB）
- 构建脚本会校验 `release/inno/` 资源齐全

## 快速上手

### 重新构建配置台

需要 Rust 工具链（cargo 在 PATH 中）：

```bash
# 推荐：release 构建并复制到 release/，同时校验资源齐全
py -3 scripts/build_gui_rust.py
py -3 scripts/build_gui_rust.py --debug   # debug 构建（带控制台，便于调试）

# 或直接 cargo（在 gui-rust/ 目录内）
cd gui-rust
cargo run
cargo build --release    # 产物 gui-rust/target/release/inno-build-gui.exe
```

::: warning 旧版 Python 脚本不可用
`scripts/build.py` 与 `scripts/build_gui.py` 的配置路径仍写死为项目根 `ROOT/build.json`，而当前配置已迁移到 `release/inno/`，这两个脚本及 `package.json` 里对应的 `npm run build*` 命令**无法直接使用**；日常打包请用 Rust 配置台。
:::

### 发布布局

```text
release/
├── inno-build-gui.exe       # 配置台（release 无控制台窗口）
├── inno/                    # build.json + profiles/ + Main.iss 模板
├── Inno Setup/ISCC.exe      # 随包编译器
└── dist/                    # 产物 <name>_<version>.exe
```

## 排障

运行安装包时加 `/LOG=install-debug.log` 生成详细安装日志；安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。

## 注意事项

::: tip 便携版
开启 `switches.PortableBuild` 后不写卸载注册表、最低权限、解压即用，产物名带 `_Portable` 后缀。
:::

---
title: '第三方依赖'
tagline: 'inno-kit 第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
---

[← 返回 inno-kit](/projects/innokit/)

本页清单逐库核实：版本逐字取自 `Cargo.lock`；协议为 SPDX 标识，双许可写作 `MIT OR Apache-2.0`；本地/路径依赖单独标注。

## 直接依赖（`gui-rust/Cargo.toml`，版本以 `gui-rust/Cargo.lock` 为准）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| **windui** | 0.39.1 | 本地 crate，MIT OR Apache-2.0 | **本地路径依赖** `path = "../../wind-ui-rust"`：GUI 框架（tiny-skia 软渲染 + Win32/DirectWrite 原生窗口），表单 / 列表 / 对话框全部由它绘制；default features `svg` / `d2d` / `wayland` / `i18n` |
| serde | 1.0.229 | MIT OR Apache-2.0 | 配置结构体序列化（`derive`），build.json / profiles 读写 |
| serde_json | 1.0.154 | MIT OR Apache-2.0 | build.json 解析与写回 |
| regex | 1.13.2 | MIT OR Apache-2.0 | 版本号提取与校验、ISCC 输出解析 |
| uuid | 1.29.3 | MIT OR Apache-2.0 | 生成新 GUID（`v4` feature） |
| embed-resource | 3.0.12 | MIT | **build-dependencies**：把 `version.rc`（exe 图标 + 版本信息）编进产物，非 Windows 自动跳过 |

## 关键传递依赖（经 windui 与上述直接依赖进入，版本取 `Cargo.lock`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| tiny-skia | 0.12.0 | BSD-3-Clause | windui 的 CPU 光栅渲染核心 |
| resvg | 0.50.0 | MIT OR Apache-2.0 | SVG 解码（windui `svg` feature） |
| rfd | 0.17.2 | MIT | 原生文件 / 目录选择对话框（windui PickDialog，阻塞 API） |
| toml | 1.2.3+spec-1.1.0 | MIT OR Apache-2.0 | windui 主题配置（TOML 映射） |
| windows / windows-core | 0.62.2 / 0.62.2 | MIT OR Apache-2.0 | windui 的 Windows 平台后端（Win32 + GDI + DirectWrite + D2D） |
| log | 0.4.35 | MIT OR Apache-2.0 | windui 日志门面 |
| regex-automata | 0.4.19 | MIT OR Apache-2.0 | regex 的自动机引擎 |
| getrandom | 0.2.17 | MIT OR Apache-2.0 | uuid v4 的随机数来源 |

> 外部工具依赖（非 crate）：随包 Inno Setup 6.7.3 Unicode 编译器（`release/Inno Setup/ISCC.exe` 等，版本口径见 README 与 package.json 描述），按其官方 **Inno Setup License** 属自由软件专有许可（非 OSI）：允许任意用途（含商用）使用、修改与再分发，但须保留版权声明、二进制分发保留出处声明、修改版须明确标注；`Main.iss` 模板另含 `include/Code.iss`、`botva2.iss` 与 `resource/` 皮肤资源。

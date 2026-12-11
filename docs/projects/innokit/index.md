---
layout: DocLayout
sidebar: false
title: 'Inno Setup 打包工具 (inno-kit)'
tagline: '图形化 Windows 安装包制作工具，配置集中、打包一键完成'
tags: [工具, Windows, 安装器]
icon: /icons/innokit.svg
iconBg: 'linear-gradient(135deg, rgba(255,166,87,0.22), rgba(255,166,87,0.06))'
github: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
download: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
website: https://37o3u85x3zk0c8z1k2a.traesite.cn/
version: v1.1.6
platform: Windows x64
type: 开发者工具
stack: 'Rust + Wind UI'
---

inno-kit（仓库内项目名 `inno-build-lite`）是基于 **Inno Setup 6.7.3（Unicode）** 的 Windows 安装包制作模板，唯一构建单元是 `gui-rust/` 下的 Rust 配置台（crate `inno-build-gui`，windui 桌面 GUI）。设计理念是「配置集中，模板不动」：所有可配置项集中在 `release/inno/build.json`，主安装脚本 `Main.iss` 是模板文件、永不修改。

发布目录 `release/` 自包含：配置台 exe + 配置模板 + 随包 Inno Setup 编译器（最小集约 12 MB）+ 产物目录，拷走即用，目标机器无需 Python / Node，也无需另装 Inno Setup。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [inno-kit 文档中心](/projects/innokit/README.html) |
| 使用指南 | 直接出包与配置台操作 | [01 制作安装包](/projects/innokit/guide/01-build-installer.html) |
| 参考手册 | build.json 字段与命令行 | [01 配置项](/projects/innokit/reference/01-configuration.html) |
| 部署运维 | 构建配置台与发布布局 | [01 构建与发布](/projects/innokit/deploy/01-build-and-release.html) |
| 开发维护 | 架构、脚本、故障排查 | [01 架构与组件](/projects/innokit/dev/01-architecture.html) |

## 注意事项

::: warning 版本口径
产品版本由 `release/inno/build.json` 的 `version` 字段决定（当前产物文件名 `1.1.6`）；`gui-rust/Cargo.toml` 的 `0.0.1` 是配置台 crate 自身的版本，不参与安装包命名。
:::

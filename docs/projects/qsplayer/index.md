---
layout: DocLayout
sidebar: false
title: '音视频播放器 (qsPlayer)'
tagline: '基于 libmpv 的桌面音视频播放器，支持转码、裁剪与加密视频播放'
tags: [桌面端, Windows, Rust]
icon: /icons/qsplayer.svg
iconBg: 'linear-gradient(135deg, rgba(210,153,34,0.22), rgba(210,153,34,0.06))'
github: https://cnb.cool/supbose/rust/player/qsPlayer
download: https://cnb.cool/supbose/rust/player/qsPlayer
website: https://qsplayer.traesite.cn/
version: v1.2.16
platform: Windows x64
type: 桌面应用
stack: 'Rust + egui + libmpv'
---

qsPlayer 是一个 **Rust 单一 crate、多 bin** 的桌面音视频工具集（`Cargo.toml` 内 8 个 `[[bin]]`，其中 6 个维护中、2 个已搁置）。解码、音画同步、seek 与硬件解码全部交给 libmpv，本项目只负责窗口、控件与交互；画面经 mpv render API 直出 GPU 纹理，无 CPU 拷贝。

各功能拆成独立可执行文件，彼此通过**同目录 sibling exe** 或**收件箱目录**协作，不共享进程内存：播放器点「转码 / 剪裁 / 加密」时拉起（或复用）对应窗口，把当前文件经 `--add=<路径>` 或 `%TEMP%\qs*-inbox` 投递过去。UI 全部基于 eframe/egui 自绘。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [qsPlayer 文档中心](/projects/qsplayer/README.html) |
| 使用指南 | 六个应用各一篇（播放/转码/裁剪/加密/批量/托盘） | [01 qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) |
| 参考手册 | 命令行参数、配置与快捷键 | [01 命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html) |
| 部署运维 | 构建、分发布局与运行库 | [01 构建与打包](/projects/qsplayer/deploy/01-build-and-package.html) |
| 开发维护 | 架构、各 bin 职责、排障 | [01 架构与工具集](/projects/qsplayer/dev/01-architecture.html) |

## 注意事项

::: warning 版本口径
版本号唯一来源是 `package.json`（当前 `1.2.16`）；`Cargo.toml` 里的 `0.1.3` 只是包标识，不参与发版命名。
:::

::: tip 已搁置的 bin
`qsEdit`（src/edit.rs）与 `qsEditNew`（src/edit_new.rs）自 2026-11-12 起停止开发，仅留作历史备份、源码零改动；剪辑 / 裁剪能力统一由 qsCut 接管，发版白名单不含这两个 exe。
:::

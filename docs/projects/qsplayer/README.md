---
layout: DocLayout
sidebar: false
title: 'qsPlayer 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 是 Rust 单 crate 多 bin 的桌面音视频工具集：6 个维护中的可执行文件覆盖播放、转码、剪裁、加密播放、批量加解密与系统托盘。**每个应用单独一篇完整专题**（使用指南下 6 篇），共性内容放参考手册、部署运维与开发维护。本页按四类组织全部 13 篇文档。

- 当前版本：`1.2.16`（以 `package.json` 为准）
- 技术栈：Rust + egui + libmpv（渲染走 glow，禁用 wgpu）
- 各 bin 经 sibling exe 或收件箱目录协作，不共享进程内存

## 文档分类

### 使用指南（每个应用单独一篇）

| 文档 | 内容 |
| --- | --- |
| [01 qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) | 主窗口：打开媒体、播放列表、快捷键、历史续播、工具箱 |
| [02 qsTranscode 转码压缩](/projects/qsplayer/guide/02-qstranscode.html) | 参数档案、四态按钮、进程级暂停、收件箱入列 |
| [03 qsCut 视频裁剪](/projects/qsplayer/guide/03-qscut.html) | 五段布局、入出点区间、毫秒级导出 |
| [04 qsVault 加密播放](/projects/qsplayer/guide/04-qsvault.html) | `.qsv` 容器、`qsv://` 流式播放、许可证与 TOTP |
| [05 qsVaultList 批量加解密](/projects/qsplayer/guide/05-qsvaultlist.html) | 三选一认证、多密钥、批量任务、播放与暂停两套控制 |
| [06 qsTray 系统托盘](/projects/qsplayer/guide/06-qstray.html) | 独立常驻、单实例互斥、双击拉起/激活、右键菜单 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html) | 各 exe 参数、快捷键表、共享配置、环境变量 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与打包](/projects/qsplayer/deploy/01-build-and-package.html) | mpv 库准备、构建命令、分发布局、运行库依赖 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与工具集](/projects/qsplayer/dev/01-architecture.html) | 多 bin 结构、协作机制、各 exe 职责 |
| [02 加密与安全设计](/projects/qsplayer/dev/02-security.html) | .qsv 容器、密钥派生、许可证与保护边界 |
| [03 故障排查](/projects/qsplayer/dev/03-troubleshooting.html) | DLL、字体、wgpu、打包常见问题 |

## 推荐阅读路径

- **使用者**：按需要用哪个应用读哪篇——[qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) / [qsTranscode 转码](/projects/qsplayer/guide/02-qstranscode.html) / [qsCut 裁剪](/projects/qsplayer/guide/03-qscut.html) / [qsVault 加密](/projects/qsplayer/guide/04-qsvault.html) / [qsVaultList 批量](/projects/qsplayer/guide/05-qsvaultlist.html) / [qsTray 托盘](/projects/qsplayer/guide/06-qstray.html)。
- **查参数与协作协议**：[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)（全 exe 参数、共享配置、收件箱双轨编码）。
- **开发者**：[架构与工具集](/projects/qsplayer/dev/01-architecture.html) → [加密与安全设计](/projects/qsplayer/dev/02-security.html) → [故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。

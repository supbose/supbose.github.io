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

qsPlayer 是 Rust 单 crate 多 bin 的桌面音视频工具集：6 个维护中的可执行文件覆盖播放、转码、剪裁、加密播放、批量加解密与系统托盘。本页按四类组织全部 9 篇文档。

- 当前版本：`1.2.16`（以 `package.json` 为准）
- 技术栈：Rust + egui + libmpv（渲染走 glow，禁用 wgpu）
- 各 bin 经 sibling exe 或收件箱目录协作，不共享进程内存

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 播放与日常使用](/projects/qsplayer/guide/01-playback.html) | 打开文件、播放列表、快捷键、历史收藏、续播 |
| [02 转码、裁剪与加密](/projects/qsplayer/guide/02-transcode-cut-vault.html) | 批量转码、区间裁剪、加密播放与批量加解密 |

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

- **使用者**：[01 播放与日常使用](/projects/qsplayer/guide/01-playback.html) → [转码、裁剪与加密](/projects/qsplayer/guide/02-transcode-cut-vault.html)。
- **开发者**：[架构与工具集](/projects/qsplayer/dev/01-architecture.html) → [加密与安全设计](/projects/qsplayer/dev/02-security.html)。

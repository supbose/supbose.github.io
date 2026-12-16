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

- 当前版本：`1.2.17`（以 `package.json` 顶层 `version` 为准）
- 技术栈：Rust + egui + libmpv（渲染走 glow，禁用 wgpu）
- 各 bin 经 sibling exe 或收件箱目录协作，不共享进程内存

## 文档分类

### 使用指南（每个应用单独一篇）

| 文档 | 内容 |
| --- | --- |
| [01 qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) | 主窗口：打开媒体、播放列表、快捷键、历史续播、工具箱 |
| [02 qsTranscode 转码压缩](/projects/qsplayer/guide/02-qstranscode.html) | 参数档案、四态按钮、进程级暂停与 PID 复用防护、输出格式、收件箱入列 |
| [03 qsCut 视频裁剪](/projects/qsplayer/guide/03-qscut.html) | 五段布局、入出点区间、真实波形、分割删段与毫秒级导出 |
| [04 qsVault 加密播放](/projects/qsplayer/guide/04-qsvault.html) | `.qsv` 容器、`qsv://` 流式播放、许可证与 TOTP |
| [05 qsVaultList 批量加解密](/projects/qsplayer/guide/05-qsvaultlist.html) | 三选一认证、多密钥、批量任务、设置页 TOTP 续期、播放与暂停两套控制 |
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

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/qsplayer/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **使用者**：按需要用哪个应用读哪篇——[qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) / [qsTranscode 转码](/projects/qsplayer/guide/02-qstranscode.html) / [qsCut 裁剪](/projects/qsplayer/guide/03-qscut.html) / [qsVault 加密](/projects/qsplayer/guide/04-qsvault.html) / [qsVaultList 批量](/projects/qsplayer/guide/05-qsvaultlist.html) / [qsTray 托盘](/projects/qsplayer/guide/06-qstray.html)。
- **查参数与协作协议**：[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)（全 exe 参数、共享配置、收件箱双轨编码）。
- **开发者**：[架构与工具集](/projects/qsplayer/dev/01-architecture.html) → [加密与安全设计](/projects/qsplayer/dev/02-security.html) → [故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。

## 文档约定

- **命令执行目录**：构建命令在含 `Cargo.toml` 的仓库根执行；各 exe 的启动参数见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)，每篇「快速上手」会再标注执行目录与前置条件。
- **源码路径写法**：`src/main.rs`（播放器）、`src/transcode.rs`、`src/cut.rs`、`src/vault.rs`、`src/vault_list.rs`、`src/tray.rs`；共享模块以 `src/kit/`、`src/shell.rs` 等仓库根相对路径书写。
- **环境变量**：调试用 `QS_DEBUG_WIN=1` 输出窗口枚举诊断；其余共享配置与收件箱路径见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。
- **数据路径**：统一写 `%APPDATA%/qsPlayer/` 与 `%TEMP%/qs*-inbox`，不写本机实际用户目录。
- **链接规则**：跨页一律写真实 `.html` 路径（`cleanUrls: false`）；同类目录内部可用相对 `.md`，一篇内不混用两种风格。
- **版本真源**：项目根 `package.json` 顶层 `version`（当前 `1.2.17`）。`Cargo.toml` 中的 `0.1.3` 只是包标识，不参与发版命名；`projects.js` 与总览页 `version` 必须与 `package.json` 一致。`site/site.config.json` 是官网页面单独读取的版本（源码里当前为 `v1.2.15`），不与发版版本自动同步。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码冲突时以谁为准？</h4>
    <p>以源码为准。播放器、转码、裁剪、加密各自的行为边界都从代码与配置取证；如果文档与当前 exe 表现不同，请先按源码核对，再把差异反馈给维护者。</p>
  </div>
  <div class="faq-item">
    <h4>为什么每个应用单独一篇，而不是按功能拆到四类？</h4>
    <p>六个维护中的应用都能独立启动、独立使用，按应用拆篇才能让只读一篇的读者独立用起来；共性配置、全 exe 参数表与跨进程协作协议集中在参考手册与架构篇，避免六篇重复复制。这是约定 4.6 的多应用规则，不是历史遗留。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 <code>qsEdit</code> / <code>qsEditNew</code> 没有单独篇目？</h4>
    <p>两者自 2026-11-12 起已搁置，仅留历史备份、源码零改动，剪辑 / 裁剪统一由 <code>qsCut.exe</code> 接管，发版白名单不含这两个 exe。状态说明只在[架构与工具集](/projects/qsplayer/dev/01-architecture.html)保留一段，不要为它们新建文档。</p>
  </div>
  <div class="faq-item">
    <h4>为什么站内链接要写 .html？</h4>
    <p>站点 <code>cleanUrls: false</code>，Markdown 发布为同名 HTML；写 <code>.md</code> 会 404。构建器又开启了 <code>ignoreDeadLinks</code>，死链不会让构建失败，索引表里的链接需人工核对。</p>
  </div>
</div>

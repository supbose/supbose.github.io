---
layout: DocLayout
sidebar: false
title: '架构与工具集'
tagline: '多 bin 结构、协作机制与六个维护中 exe 的职责'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 是 Rust 单一 crate、多 bin 项目：8 个 `[[bin]]`，6 个维护中、2 个已搁置。各 exe 不共享进程内存，通过 sibling exe 或收件箱目录协作。

## 核心特性

### 维护中的六个 bin

- **qsPlayer（src/main.rs）**：主播放器，无边框自绘、libmpv 渲染、播放列表、历史收藏与工具箱入口
- **qsTranscode（src/transcode.rs）**：mpv 编码模式后台转码，进程级挂起 ffmpeg 实现暂停 / 恢复
- **qsCut（src/cut.rs）**：区间裁剪，复用主播放器的 libmpv 预览与音频波形解码
- **qsVault（src/vault.rs）**：`.qsv` 加密容器的流式解密播放
- **qsVaultList（src/vault_list.rs）**：目录导入、多线程批量加解密任务列表
- **qsTray（src/tray.rs）**：常驻独立进程，裸 Win32（`Shell_NotifyIconW`），全局互斥体单实例

### 已搁置的 bin

`qsEdit`（src/edit.rs）与 `qsEditNew`（src/edit_new.rs）自 2026-11-12 起停止开发，仅留作历史备份、源码零改动；剪辑 / 裁剪能力由 qsCut 接管。

### UI 与渲染

UI 全部基于 eframe/egui 自绘（`src/kit` 设计令牌 → 基础组件 → 页面模板），无第三方控件库。画面经 mpv render API 直出 GPU 纹理，无 CPU 拷贝。

## 协作机制

1. **sibling exe**：播放器点工具箱菜单拉起对应 exe（单实例复用，已开着就置顶）
2. **收件箱目录**：`%TEMP%\qs*-inbox`，请求文件先写 `.tmp` 再 rename 成 `.txt`；播放器与转码各有独立收件箱互不串扰
3. **共享存储**：`qsplayer.db`（SQLite）与 `qsCommon.prefs` 跨 bin 共享档案、历史与设置

## 技术栈

libmpv（渲染）、egui/eframe（UI）、symphonia（音频元数据与波形）、rusqlite/sea-orm（存储）、Argon2id + ChaCha20 + BLAKE3（加密）、Win32 API（托盘 / DLL 搜索路径）。完整版本见[依赖页](/projects/qsplayer/deps.html)。

## 注意事项

::: tip 禁用 wgpu
mpv render API 只支持 OpenGL；启用 wgpu 会让画面绕系统内存，硬件解码零拷贝优势作废。
:::

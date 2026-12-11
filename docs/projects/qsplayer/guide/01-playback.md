---
layout: DocLayout
sidebar: false
title: '播放与日常使用'
tagline: '主播放器操作、播放列表、快捷键、历史收藏与续播'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 主播放器（`src/main.rs`）负责本地音视频播放：无边框自绘窗口，打开文件 / 命令行传参 / 窗口拖放三种入口。解码、音画同步、seek 与硬件解码全部交给 libmpv，画面经 mpv render API 直出 GPU 纹理。

## 核心特性

- 无边框自绘窗口，标题栏、空状态、控制条全部自绘
- 播放列表四种循环模式：顺序 → 列表循环 → 单曲循环 → 随机；进度拖动、音量、倍速、全屏
- 底部状态栏显示时长、分辨率、编码器、丢帧；音频文件用 symphonia 探测元数据并绘制频谱
- 播放历史与收藏落 SQLite（`%APPDATA%\qsPlayer\qsplayer.db`），历史支持「续播」
- 工具箱菜单三项：剪裁 → qsCut、转码 → qsTranscode、加密 → qsVaultList
- 文件关联注册：双击关联文件时若窗口已开，经播放器专用收件箱投递

## 快速上手

```bash
qsPlayer.exe "D:\Media\影片.mkv"            # 命令行直接打开；也可拖放文件到窗口
qsPlayer.exe --uitpl                        # UI 模版演示页（列表态）；--uitpl-empty 为空状态
```

## 快捷键

<div class="kbd-table-wrap">

| 快捷键 | 功能 |
| --- | --- |
| <kbd>Space</kbd> | 播放 / 暂停 |
| <kbd>←</kbd> / <kbd>→</kbd> | 快退 / 快进 5 秒 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 音量增 / 减 5 |
| <kbd>M</kbd> | 静音开关 |
| <kbd>F</kbd> | 全屏开关 |
| <kbd>Ctrl</kbd> + <kbd>O</kbd> | 打开文件 |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | 打开文件夹（导入全部媒体到列表） |
| <kbd>Esc</kbd> | 退出全屏 / 关闭弹窗 |

</div>

更多参数见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。

## 注意事项

::: tip 画质保真
mpv 的 render API 只支持 OpenGL，本项目禁用 wgpu、只用 glow，硬件解码零拷贝直接送进 UI。
:::

---
layout: DocLayout
sidebar: false
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
title: 'qsCut 视频裁剪'
tagline: '区间裁剪：五段布局、真实预览、入出点导出，含格式复用与排障'
stack: 'Rust + egui + ffmpeg'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsCut（`src/cut.rs`）是独立的视频裁剪窗口，接管了原 qsEdit 的剪辑 / 裁剪职责。播放器「工具箱 → 剪裁」、转码列表「视频裁剪」按钮都通过 `--add=<路径>` 把文件交给它编辑裁剪。本篇写全这一个应用：布局、区间语义、导出格式与排障。qsEdit / qsEditNew 已搁置（源码零改动、不在发版白名单），见[架构与工具集](/projects/qsplayer/dev/01-architecture.html)。

## 核心特性

- **五段布局**：预览 + 入点 / 出点 + 时长 + 导出格式 + 任务，一屏完成裁剪配置。
- **真实预览**：拖动入出点时预览对应片段，不只是填数字。
- **毫秒级区间**：入点与出点以毫秒精度处理，导出按选中区间切片，不改动源文件。
- **格式复用**：输出格式复用 [qsTranscode](/projects/qsplayer/guide/02-qstranscode.html) 的参数档案，两套工具的配置一致。
- **外部投递**：`--add=<路径>` 冷启动带入文件；播放器与转码窗口都能把当前文件送进来。

## 使用场景

- **截取片段**：从播放器工具箱或转码列表把文件交给 qsCut，选区间导出。
- **批量裁剪**：多段区间依次导出成独立文件，源文件保持不动。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| ffmpeg | 裁剪导出依赖 ffmpeg，随分发包或系统 PATH 提供 |
| feature | 该 bin 需 `store-db` |
| 源文件 | 需可正常解码；加密的 `.qsv` 先用 [qsVault](/projects/qsplayer/guide/04-qsvault.html) 解密（链接见站内） |

### 启动与裁剪

```bash
qsCut.exe --add="D:\Media\a.mp4"    # 冷启动剪裁窗口并带入文件
```

1. 用播放器「工具箱 → 剪裁」或直接命令行 `--add` 打开目标文件。
2. 在预览里拖出入点与出点，确认时长显示符合预期。
3. 选导出格式（复用转码档案），提交任务。
4. 到任务区查看进度与输出文件。

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 区间准确 | 导出后播放成品 | 起止点与预览一致，误差在毫秒级 |
| 源文件不变 | 对比源文件修改时间 | 裁剪不写回源文件 |
| 格式一致 | 与转码同档案导出 | 编码参数与 qsTranscode 一致 |

## 配置

裁剪没有独立配置文件：参数档案与历史共用 SQLite `%APPDATA%\qsPlayer\qsplayer.db`，输出格式定义见 `src/encode_format.rs`。跨应用共享设置见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。

## 区间语义与导出链

```text
源文件（只读）
   │  --add 带入 / 工具箱投递
   ▼
预览 → 入点 / 出点（毫秒）→ 时长
   │  选导出格式（复用转码档案）
   ▼
ffmpeg 按区间切片 → 输出新文件（不写回源）
```

入点与出点是半开区间语义（含入点、不含出点），时长由两者差值算出。导出时按这两个毫秒值定位关键帧并切片；若源文件关键帧稀疏，导出起点可能被对齐到最近关键帧，这是 ffmpeg 切片的行为，不是 qsCut 的 bug。

## 注意事项

::: tip 与转码共用档案
裁剪的输出格式直接复用 qsTranscode 的参数档案，改档案会同时影响两个工具。要单独调裁剪输出，先确认是否会影响已存的转码任务。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 导出起点偏移 | 源文件关键帧间隔 | 稀疏关键帧会被 ffmpeg 对齐到最近帧 |
| 打不开文件 | 是否加密 `.qsv` | 加密文件先解密；qsCut 不处理密文容器 |
| 工具箱剪裁没反应 | 本窗口是否已开、命令行参数传递 | `--add` 用 `OsString`，非 UTF-8 路径也应正常 |

通用故障见[故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。

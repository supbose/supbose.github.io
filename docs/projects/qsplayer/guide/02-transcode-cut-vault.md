---
layout: DocLayout
sidebar: false
title: '转码、裁剪与加密'
tagline: '批量转码压缩、区间裁剪、加密播放与批量加解密'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 把转码、剪裁、加密拆成独立 exe，播放器通过 sibling exe 或收件箱把当前文件投递过去。本文覆盖 qsTranscode、qsCut、qsVault、qsVaultList 的日常用法。

## 核心特性

### qsTranscode — 转码压缩

- 用 mpv 编码模式在后台线程逐文件执行，视频重编码、抽音轨成 MP3
- 批量主按钮四态：全部转换 → 全部暂停 → 继续转码 → 停止中…；暂停是**进程级挂起 ffmpeg 子进程**，`.part` 保留，恢复后续写同一文件
- 参数档案存 SQLite，与 qsCut 共用；输出格式同时决定封装器、编码器与扩展名

### qsCut — 视频剪裁

- 五段纵向下钻布局：标题栏 / 预览区 + 文件列表 / 可剪切播放条 / 音频轨 / 底部操作条
- 预览用与播放器同一份 `player.rs`（libmpv → FBO → egui 纹理）真实出画面；音频轨绘制真实 PCM 峰值包络
- 剪切区间经 `ExportPlan` 转成 ffmpeg `-ss`/`-t` 参数后台导出：先写 `.part`，成功改名，失败清理

### qsVault — 加密播放

- 把媒体加密为 `.qsv` 容器，解锁后经 `qsv://` 协议交给 libmpv **流式解密播放，明文不落盘**
- 一个 exe 四态：Locked / Playing / Encrypting / Decrypting

### qsVaultList — 批量加解密

- 目录导入、多线程批量加解密任务列表；行右键菜单支持加密 / 解密 / 暂停 / 取消 / 删除
- 多把密钥 + 别名：许可证与 TOTP 列表缓存，解密按文件头 license_id 跨列表解析钥匙
- 双击数据行 = 播放文件：明文拉 qsPlayer、加密拉 qsVault 流式播放，绝不触发加解密

## 快速上手

```bash
qsTranscode.exe --add="D:\Media\a.mp4"      # 冷启动并加入待转列表（可重复传）
qsTranscode.exe --demo --params             # 示例数据 + 启动即展开参数面板
qsCut.exe --add="D:\Media\a.mp4"            # 冷启动剪裁窗口并带入文件
qsVault.exe --add="D:\Media\a.qsv"          # 打开加密文件（口令只在窗口输入）
```

加密与安全细节见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。

## 注意事项

::: warning 加密保护边界
能挡第三方播放器直读、拷贝泄露、离线爆破提速；挡不住同账户进程读内存、翻拍 / HDMI 采集、播放中实时篡改。口令丢失不可恢复。
:::

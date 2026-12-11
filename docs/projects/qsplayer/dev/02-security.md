---
layout: DocLayout
sidebar: false
title: '加密与安全设计'
tagline: '.qsv 容器、密钥派生、许可证体系与保护边界'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsVault 把媒体加密为 `.qsv` 容器，解锁后经 `qsv://` 协议交给 libmpv 流式解密播放，明文不落盘。本文说明加密内核、许可证体系与保护边界。

## 核心特性

### 加密内核（src/crypto.rs）

- Argon2id 内存硬化派生 + ChaCha20 流加密
- 新文件摘要用 BLAKE3-256（实测 2.8 GiB/s），旧文件 SHA-256 按 flags 兼容读回
- 2026-11-17 起新文件带 `keyed_mac` 头 MAC

### 许可证体系（src/vault_license.rs）

- `.qsvlic` 序列号许可证 + TOTP 二因子
- 凭据缓存走 DPAPI 保护；口令不进 argv / 收件箱 / 环境变量，用完立即 `zeroize`
- 硬纪律：口令错与文件坏同一条提示；锁定 = 就地清零；口令丢失不可恢复必须在锁屏明说

### 批量加解密（qsVaultList）

- 多把密钥 + 别名：许可证（QSC1 v5）与 TOTP（QTT v2）列表缓存，加密用「选中把」，解密按文件头 license_id 跨列表解析钥匙
- 暂停落在工作线程块边界（Condvar 真停线程）
- 双击数据行 = 播放文件，经一次性令牌通道递送凭据免输直进，绝不触发加解密

## 保护边界

::: warning 能挡什么
第三方播放器 / ffprobe 直读、拷贝途中泄露、离线爆破提速（Argon2id）。
:::

::: danger 挡不住什么
同账户进程读内存、翻拍 / HDMI 采集、播放中实时篡改（流密码非 AEAD）。口令丢失不可恢复。序列号是 `.qsvlic` 的 KDF 口令，不是 `.qsv` 文件本身的解密钥匙。
:::

## 注意事项

::: warning 无防截屏
当前版本不提供任何防截屏能力：屏幕内容可被 OBS、Win+Shift+S、任务栏缩略预览正常捕获。
:::

---
layout: DocLayout
sidebar: false
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
title: 'qsVault 加密播放'
tagline: '.qsv 加密容器、qsv:// 流式播放、许可证与 TOTP，明文不落盘'
stack: 'Rust + egui + Argon2id + ChaCha20'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsVault（`src/vault.rs`）是独立的加密视频容器工具：把媒体文件加密成 `.qsv` 容器，解锁后经 `qsv://` 自定义协议交给 libmpv 播放，明文不落盘。配套的 qsVaultList 负责批量加解密与密钥管理（见[qsVaultList](/projects/qsplayer/guide/05-qsvaultlist.html)）。本篇写全 qsVault 这一个应用的用法与数据链；加密内核与保护边界的共性设计见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。

## 核心特性

- **加密容器**：媒体加密成 `.qsv`，Argon2id 派生密钥、ChaCha20 流加密，明文不落盘。
- **流式播放**：解锁后经 `qsv://` 自定义协议交给 libmpv 边解密边播，不生成临时明文文件。
- **口令不进 argv**：口令只在窗口输入，绝不进 argv / 收件箱 / 环境变量，用完立即 `zeroize`。
- **二因子授权**：许可证（`.qsvlic`）与 TOTP 独立密钥，验码后信任期 30 天，与许可证无关。
- **格式演进**：v1 / v2 容器格式，v2 解锁需配套许可证 / TOTP 钥匙。
- **批量入口**：需要批量加解密与多密钥管理时用 qsVaultList。

## 使用场景

- **保护隐私视频**：把视频加密成 `.qsv`，配许可证或 TOTP 二因子，明文不落盘。
- **安全播放**：解锁后直接播放，不生成可被第三方读到的临时明文。
- **密钥管理**：需要多把密钥 + 别名、批量加解密时转到 qsVaultList。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| feature | 该 bin 需 `vault-crypto` |
| 凭据 | 加密需口令；解锁 v2 容器还需配套 `.qsvlic` 或 TOTP 钥匙 |
| 密钥保管 | `.qsvlic` 与密钥文件妥善保管，丢失无法恢复 |

### 加密与播放

```bash
qsVault.exe --add="D:\Media\a.qsv"    # 打开加密文件（口令只在窗口输入，不进 argv）
```

1. 在 qsVault 窗口选择「加密」，指定源文件与口令，生成 `.qsv`。
2. 用 `--add` 或在窗口内打开 `.qsv`，输入口令 / 导入许可证。
3. 解锁后经 `qsv://` 协议直接播放，全程无明文落盘。

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 密文不可读 | 用 ffprobe / 文本编辑器打开 `.qsv` | 看不到视频内容 |
| 明文不落盘 | 播放期间检查临时目录 | 无解密后的明文媒体文件 |
| 口令不外泄 | 检查进程命令行 `wmic`/任务管理器 | argv 中无口令 |
| 解锁播放 | 正确口令 + 许可证解锁 | 正常播放 |

## 配置

加密相关的许可证缓存与本机 TOTP 密钥与 qsVaultList 互通：缓存位置、信任期与别名管理见[qsVaultList](/projects/qsplayer/guide/05-qsvaultlist.html)；加密内核参数见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。

## 加密播放的数据链

```text
.qsv 文件（密文容器）
   │
   ├─ 解锁：Argon2id 派生密钥 → ChaCha20 流解密
   │         明文不落盘
   ▼
qsv:// 自定义协议 → libmpv 流式解密播放
   │
   └─ 一次性令牌通道递送凭据（qsVaultList 双击数据行时）
       └─ 免输直进，绝不触发加解密
```

口令 / 许可证 / TOTP 三选一认证，序列号是 `.qsvlic` 许可证文件的 KDF 口令（归一化后 Argon2id 派生文件密钥），**不是** `.qsv` 视频文件本身的解密钥匙。多密钥解析与容器格式演进见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。

## 注意事项

::: warning 加密威胁模型（如实口径）
`.qsv` 能挡住第三方播放器 / ffprobe / 文本编辑器直接看内容，但**不能**防御能注入本应用的恶意软件、内存抓取、屏幕录制。详细边界见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。
:::

::: warning 凭据写入剪贴板
展开结果卡后的「复制密钥」会把完整凭据写进系统剪贴板，请在使用后及时清理，并与 `.qsvlic` 分开保管。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 解锁失败 | 口令 / 许可证是否配套 | v2 容器需口令 + 许可证 / TOTP 双重材料 |
| 播放无画面 | 是否经 `qsv://` 协议 | 直接用普通文件方式打开密文不会解密 |
| 加密很慢 | 文件大小与 Argon2id 参数 | 大文件派生与流加密耗时随体积增长 |

通用故障见[故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。

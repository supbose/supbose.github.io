---
layout: DocLayout
sidebar: false
title: 'qsc 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
---

[← 返回 qsc](/projects/qsc/)

## 介绍

青数安全中心是本地优先的 Android 二次验证 App，单一 app 构建单元 + 三个自建 AAR 库（udb / qup / scan）。本页按四类组织全部 10 篇文档。

- 当前版本：`1.7.20`（`gradle.properties` 的 `QSC_VERSION_NAME`）
- 技术栈：Kotlin + Jetpack Compose，Room + SQLCipher 本地加密存储
- 三个 AAR：udb 1.1.17（云备份存储）、qup 1.1.22（在线升级）、scan 1.0.13（扫码）

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 日常使用](/projects/qsc/guide/01-daily-use.html) | 录入令牌、出码、应用锁、加密备份、纯本地模式 |
| [02 扫码登录确认](/projects/qsc/guide/02-scan-login.html) | PC 扫码登录确认、白名单校验、令牌录入扫码 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 构建配置](/projects/qsc/reference/01-build-config.html) | gradle.properties 全表、URL 校验、签名与升级开关 |
| [02 udb 云备份存储库](/projects/qsc/reference/02-udb.html) | 六种驱动、JSON 配置、写入队列与双向同步 |
| [03 qup 在线升级库](/projects/qsc/reference/03-qup.html) | 多地址故障转移、完整性校验、身份三重校验 |
| [04 scan 扫码库](/projects/qsc/reference/04-scan.html) | ScanView、单码自动 / 多码点选、图片批量识别 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/qsc/deploy/01-build-and-release.html) | assemble 命令、AAR 维护、发布打包、ABI 策略 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与模块](/projects/qsc/dev/01-architecture.html) | 功能分包、本地存储、网络闸门与三库协作 |
| [02 故障排查](/projects/qsc/dev/02-troubleshooting.html) | 备份、升级校验、许可清单、纯本地模式 |

## 推荐阅读路径

- **使用者**：[01 日常使用](/projects/qsc/guide/01-daily-use.html) → [扫码登录确认](/projects/qsc/guide/02-scan-login.html)。
- **集成 / 开发者**：[构建配置](/projects/qsc/reference/01-build-config.html) → [架构与模块](/projects/qsc/dev/01-architecture.html)，按需读三个 AAR 库参考。

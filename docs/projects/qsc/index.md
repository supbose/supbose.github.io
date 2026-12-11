---
layout: DocLayout
sidebar: false
title: '青数安全中心 (qsc)'
tagline: 'Android 动态验证码 App，替代 Google Authenticator，支持加密备份与扫码登录'
tags: [移动端, Android, 安全]
icon: /icons/qsc.svg
iconBg: 'linear-gradient(135deg, rgba(248,81,73,0.22), rgba(248,81,73,0.06))'
github: https://cnb.cool/qingshu.work/Android/qsc
download: https://qsc.us.ci/
website: https://qsc.us.ci/
version: v1.7.20
platform: Android 手机
type: 移动应用
stack: 'Kotlin + Jetpack Compose'
---

青数安全中心（包名 `com.qingshu.securitycenter`）是一款本地优先的 Android 身份与隐私守护 App，可替代 Google Authenticator、Microsoft Authenticator 等同类工具：在本机生成一次性验证码用于各类网站的二次验证，并提供扫码确认登录、应用锁、加密备份与在线升级等能力。所有令牌经 Room + SQLCipher 加密保存在本机，不上传任何第三方服务器。

本工程是**单一构建单元**：`app/` 模块直接产出 APK；三个自建库以本地 AAR 形式随包引入——`udb`（云备份存储）、`qup`（在线升级）、`scan`（扫码）。三库各自独立成仓、独立构建，经 `build_aars.py` 产出 AAR 后随包引入。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [qsc 文档中心](/projects/qsc/README.html) |
| 使用指南 | 令牌管理、扫码登录、备份与设置 | [01 日常使用](/projects/qsc/guide/01-daily-use.html) |
| 参考手册 | 构建配置与三个 AAR 库集成 | [01 构建配置](/projects/qsc/reference/01-build-config.html) |
| 部署运维 | 构建、AAR 维护与发布 | [01 构建与发布](/projects/qsc/deploy/01-build-and-release.html) |
| 开发维护 | 架构、库设计、排障 | [01 架构与模块](/projects/qsc/dev/01-architecture.html) |

## 注意事项

::: warning 版本口径
版本号唯一来源是 `gradle.properties` 的 `QSC_VERSION_NAME`（当前 `1.7.20`），`versionCode` 由它派生（major×10000 + minor×100 + patch）。
:::

---
layout: DocLayout
sidebar: false
title: '架构与模块'
tagline: '功能分包、本地加密存储、网络闸门与三个 AAR 库协作'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 是单一 app 构建单元，源码按功能分包，三个自建库以本地 AAR 引入。

## 核心特性

### App 功能分包

- `totp`：Base32 / TOTP / HOTP / SteamTotp / otpauth URI 解析
- `backup`：加密备份与仓库同步（驱动链 `CachedDriver(WriteQueueDriver(LoggedDriver(remote)), cache = DataStoreDriver)`）
- `auth`：应用锁与生物识别
- `ui/scan`：扫码登录与安全守卫
- `floating`：悬浮入口前台服务（specialUse 类型）
- `settings`：纯本地模式开关
- `network`：网络闸门
- `data`：Room + SQLCipher 本地存储与 Retrofit 远端访问

### 三个 AAR 库

| 库 | 版本 | 职责 |
| --- | --- | --- |
| udb | 1.1.17 | 云备份存储层：GitHub / Gitee 私有仓库 contents API、写入队列与后台同步 |
| qup | 1.1.22 | 在线升级：多地址故障转移版本检查、APK 下载与摘要 / 身份校验 |
| scan | 1.0.13 | 扫码：CameraX + ML Kit，单码自动 / 多码点选、图片批量识别 |

三库各自独立成仓、独立构建，经 `build_aars.py` 产出 AAR 后随包引入。集成细节见[udb](/projects/qsc/reference/02-udb.html)、[qup](/projects/qsc/reference/03-qup.html)、[scan](/projects/qsc/reference/04-scan.html)。

### 纯本地模式

`LocalOnlyPrefs` + `NetworkGate` 一键关闭全部网络功能；udb / qup 分别通过 `UdbGate.isNetworkAllowed` / `UpdateGate.isNetworkAllowed` 钩子接入宿主网络闸门，闸门关闭时库内每次请求前即被拦下，不发请求。

## 技术栈

Kotlin + Jetpack Compose，Room + SQLCipher（本地加密），Retrofit（远端），WorkManager（后台任务），MaterialKolor（动态配色），androidx.biometric（应用锁）。完整版本见[依赖页](/projects/qsc/deps.html)。

## 注意事项

::: tip 数据不上传
所有令牌经 Room + SQLCipher 加密保存在本机，不上传任何第三方服务器；云备份是用户主动配置到自己的私有仓库。
:::

---
layout: DocLayout
sidebar: false
title: '构建配置'
tagline: 'gradle.properties 全表、URL 校验、签名与升级安全开关'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的构建参数集中在 `gradle.properties`（可被命令行 `-P<KEY>=...` 临时覆盖），发版前只需改配置、不动构建脚本。

## 核心特性

所有 URL 类属性在构建期做形状校验（`^https?://`），坏地址直接构建失败、绝不进包。

## 配置属性

| 属性 | 默认值 | 用途 |
| --- | --- | --- |
| `QSC_BASE_URL` | 内网联调地址 | 后端 API 地址（登录 / 扫码白名单等） |
| `QSC_VERSION_NAME` | `1.7.20` | 版本名单一事实源，`versionCode` 由它派生 |
| `QSC_UPDATE_SERVER_URLS` | qsc.us.ci / GitHub Pages / CDN 三地址 | qup 版本检查地址列表，按序故障转移 |
| `QSC_OFFICIAL_SITE_URL` | 官方下载页 | 所有更新地址不可用时前台引导入口 |
| `QSC_CDN_BASE_URL` | `https://qsc.cdn.qcsm.ltd/down/` | 相对 downloadUrl 拼接为完整下载地址 |
| `QSC_GITHUB_API_URL` / `QSC_GITEE_API_URL` | 官方公开 API | 云备份令牌预检基地址 |
| `QSC_REQUIRE_HTTPS` | `false` | 置 true 则 release 构建强制 https 并禁止明文流量 |
| `QSC_UPDATE_CHECK_INTERVAL_HOURS` 等 4 项 | 24 / true / true / true | qup 行为开关（检查间隔 / 强制升级 / 后台检查 / 仅 WiFi 下载） |
| `QSC_DEBUG_UPDATE_*` 3 项 | true | 升级安全校验开关，**仅 debug 变体生效** |
| `QSC_KEYSTORE_*` 4 项 | 未配置 | 提供完整四项则 release 自动签名 |

## 注意事项

::: danger release 安全校验不可关
`requireChecksum` / `verifyApkIdentity` / `verifyApkSignature` 三项在 release 与 minifiedDebug 变体编译期硬锁 true，任何属性都关不掉——关掉任意一项等于允许安装未经摘要比对 / 包名校验 / 签名校验的 APK。内网联调请改用 debug 变体的 `QSC_DEBUG_UPDATE_*` 属性。
:::

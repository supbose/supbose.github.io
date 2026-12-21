---
layout: DocLayout
sidebar: false
title: '构建配置'
tagline: 'gradle.properties 全表、URL 校验、签名与升级安全开关'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的构建参数集中在 `gradle.properties`（可被命令行 `-P<KEY>=...` 临时覆盖），发版前只需改配置、不动构建脚本。本篇列出常用开关与生成链；**全部 36 项参数、四条注入通道、key.yml 白名单、库侧 API 参数与应用内配置查看页**见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)。

## 核心特性

- 所有 URL 类属性在构建期做形状校验（`^https?://\S+$`），坏地址直接构建失败、绝不进包——修补 1.7.22–1.7.24 `https//` 缺冒号导致启动闪退的事故。
- 配置有四条通道：Gradle 属性 / `package_release.py` 转发白名单（裸名）/ `.cnb.yml` shell 直读密钥 / 脚本直写 `version.json`；写错通道即「配了不生效」，详见配置注入篇。
- `QSC_ALLOW_SCREENSHOT`（默认 false）可在所有变体注入，true 解除令牌页 FLAG_SECURE；`QSC_ENABLE_CONFIG_VIEWER`（默认 false）开启「关于」长按 10 秒配置查看页。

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
| `QSC_CDN_BASE_URL_FALLBACK` | 空（不启用） | 主 CDN 全失败后的最后一跳，建议不同供应商 |
| `QSC_ALT_DOWNLOAD_URLS` | 空（入口关闭） | 升级抽屉顶部图标长按 3 秒切换的备用下载源 |
| `QSC_UPDATE_CHECK_INTERVAL_HOURS` 等 4 项 | 24 / true / true / true | qup 行为开关（检查间隔 / 强制升级 / 后台检查 / 仅 WiFi 下载） |
| `QSC_DOWNLOAD_THREADS` / `QSC_DOWNLOAD_ENABLE_RESUME` | 3 / true | 分段下载线程数（clamp 1–8）/ 断点续传（仅单线程生效）；**从 key.yml 覆盖须带 `ORG_GRADLE_PROJECT_` 前缀** |
| `QSC_DEBUG_UPDATE_*` 3 项 | true | 升级安全校验开关，**仅 debug 变体生效** |
| `QSC_ALLOW_SCREENSHOT` | `false` | true 全应用解除 FLAG_SECURE；生产勿开 |
| `QSC_ENABLE_CONFIG_VIEWER` | `false` | true 开启「关于」长按 10 秒配置查看页 |
| `QSC_KEYSTORE_*` 4 项 | 未配置 | 提供完整四项则 release 自动签名 |

## 配置到 BuildConfig 的生成链

`gradle.properties` 的属性不是运行时读的——构建期生成 `BuildConfig` 常量，代码里引用的是编译期固化值：

```text
gradle.properties（或 -PKEY=value 临时覆盖）
   │
   ▼
构建期校验：所有 URL 类属性匹配 ^https?://
   │  坏地址 → 构建直接失败，绝不进包
   ▼
BuildConfig 常量生成
   │
   ▼
代码引用（QSC_BASE_URL / QSC_UPDATE_SERVER_URLS / ...）
   │
   ├─ UpdateConfig 注入 qup
   ├─ Udb 配置注入 github/gitee 基地址
   └─ NetworkGate / AppLock 等行为开关
```

推论：**改 URL 必须重新构建**，没法像服务端配置那样热更新。发版前改 `gradle.properties` 后跑一次 clean build，确认 BuildConfig 里是新值。

## 升级安全开关的编译期硬锁

这是防"内网联调试验关进 release 包"的关键机制：

| 校验项 | release / minifiedDebug | debug 变体 |
| --- | --- | --- |
| `requireChecksum` | 编译期硬锁 `true`，属性关不掉 | `QSC_DEBUG_UPDATE_REQUIRE_CHECKSUM` 可调 |
| `verifyApkIdentity` | 硬锁 `true` | `QSC_DEBUG_UPDATE_VERIFY_APK_IDENTITY` 可调 |
| `verifyApkSignature` | 硬锁 `true` | `QSC_DEBUG_UPDATE_VERIFY_APK_SIGNATURE` 可调 |

三项作用：摘要比对（文件与服务器一致）、包名校验、签名校验（防同包名恶意包）。release 关不掉任何一项——`gradle.properties` 里写 `false` 也无效。需要放宽校验联调时，改用 debug 变体的 `QSC_DEBUG_UPDATE_*` 属性，不要在 release 配置上打主意。

## 多地址升级源的顺序与兜底

`QSC_UPDATE_SERVER_URLS` 是有序列表（qsc.us.ci / GitHub Pages / CDN），qup 按序故障转移：瞬时错误重试 1 次仍失败就切下一地址，全部不可用抛 `AllEndpointsUnavailable` —— 此时前台引导用户走 `QSC_OFFICIAL_SITE_URL` 官方下载页。三地址 + 官方页构成四级兜底，任一层失败都有下一层。

## 签名配置的完整提供规则

`QSC_KEYSTORE_*` 四项（file / password / alias / keyPassword）**要么全给、要么全不给**：完整四项时 release 自动签名；部分提供会导致构建失败或缺签名包。发版机应通过环境变量或 local.properties 提供，不要把密码写进仓库的 gradle.properties。

## 注意事项

::: danger release 安全校验不可关
`requireChecksum` / `verifyApkIdentity` / `verifyApkSignature` 三项在 release 与 minifiedDebug 变体编译期硬锁 true，任何属性都关不掉——关掉任意一项等于允许安装未经摘要比对 / 包名校验 / 签名校验的 APK。内网联调请改用 debug 变体的 `QSC_DEBUG_UPDATE_*` 属性。
:::

完整参数表、四条注入通道与配置查看页见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)；发版期的 key.yml 字段见[发版流水线与产物分发](/projects/qsc/deploy/02-release-pipeline.html)。

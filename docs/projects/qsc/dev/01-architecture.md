---
layout: DocLayout
sidebar: false
title: '架构与模块'
tagline: '功能分包、关键设计、本地加密链、网络闸门与三个 AAR 库协作'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 是单一 app 构建单元，源码按功能分包，三个自建库以本地 AAR 引入。本篇面向维护者讲清功能分包与代码入口、关键设计（DI / 信封 / 令牌刷新 / 加密链 / 应用锁 / 网络闸门）、三个 AAR 的分工。版本与依赖见[依赖页](/projects/qsc/deps.html)。

## 核心特性

### App 功能分包与代码入口

| 用户侧功能 | 代码入口 | 说明 |
| --- | --- | --- |
| 验证器令牌 | `ui/codes/CodesScreen.kt`、`totp/*` | 首页即令牌列表；TOTP/HOTP/Steam 生成 |
| 添加条目 | `ui/codes/AddEntrySheet.kt` | 扫码 / 粘贴 otpauth:// / 手动 Base32 |
| 扫一扫 / 扫码登录 | `ui/scan/ScanScreen.kt`、`data/repository/QrRepository.kt` | 单码自动确认、多码点选；防钓鱼二次确认 |
| 应用锁 | `auth/AppLock.kt`、`auth/AppLockSettings.kt` | 进程级全屏遮挡 + 双通道解锁 |
| 云备份 / 本机备份 | `backup/*`、`ui/backup/*` | GitHub/Gitee 仓库 + 自动/手动同步；`.qsc` 文件导出/恢复 |
| 升级 | `ui/update/*`、`libs/qup-release.aar` | 自动检查 + 模态升级抽屉 + 多地址故障转移 |
| 纯本地模式 | `network/NetworkGate.kt`、`settings/LocalOnlyPrefs.kt` | 应用层断网，按 NetFeature 拦截 |
| 账号 / 外观 | `ui/login/*`、`ui/theme/*` | 登录注册二验、主题色深浅与国际化 |

### 关键设计

- **手动 DI**：`AppContainer` 一次性构造单例图（不引入 Hilt）；全局仅 2 处反向依赖（`ApiClient.tokenStore` 静态注入、`TokenStore.onCleared` 回调）。
- **统一信封**：`ApiEnvelope<T>(ok, data, error)` + `unwrap(): T`（成功取 data，失败抛 `ApiException`）。
- **令牌刷新四层防护**：① AuthInterceptor 挂 Bearer 但跳过 `/auth/refresh`；② ErrorEnvelopeInterceptor 把非 2xx JSON 改写为 200（否则 Retrofit 抛 HttpException 吞掉真实 code/message）；③ RefreshTokenAuthenticator 401 时串行刷新重试（refresh token 一次性轮换，并发必然重放）；④ 业务层 `withRefresh{}` 捕获 4001 主动刷新重试。
- **本地加密四层链**：AndroidKeyStore → DB 口令 → SQLCipher 页级加密 → Room；访问令牌 / 备份密码分别经 Keystore / EncryptedSharedPreferences 加密，明文永不落盘。
- **应用锁**：`ProcessLifecycleOwner` 监听进程前后台，冷启动即锁定；顶层全屏不透明 `AppLockOverlay` 覆盖，验证通过前任何页面不可见不可交互；双通道（系统验证 + 应用锁密码）任一通过即解锁。
- **令牌页防截屏**：`AppNav` 按当前路由对 `MainActivity` 窗口动态开关 `FLAG_SECURE`——进入 `CODES` 路由即加保护，离开恢复。
- **扫码防钓鱼三道防线**：登录态前置校验 → `origin` 域名白名单（兼容 SPA hash 路由）→ 二次确认页（`ConfirmCard`，绝不自动 confirm）。
- **备份加密信封**：PBKDF2-SHA256 派生密钥 + AES-GCM，文件后缀 `.qsc`；密钥由用户密码派生（非设备绑定），换机凭密码恢复，恢复按密钥去重合并。
- **升级模态抽屉**：`UpdateDrawer` 经 `BottomSheetOverlay` 实现，`onDismiss = null` + 下载中遮罩吞点击，仅能经抽屉内按钮关闭，避免误关中断下载。
- **纯本地模式**：`NetworkGate` 按 `NetFeature`（UPDATE_CHECK / APK_DOWNLOAD / AUTH / CLOUD_BACKUP / GITHUB_AUTH / BACKUP_CHECK）拦截；切换弹二次确认、设置页常驻横幅。

### 三个 AAR 库

| 库 | 版本 | 职责 |
| --- | --- | --- |
| udb | 1.1.17 | 云备份存储层：GitHub / Gitee 私有仓库 contents API、写入队列与后台同步 |
| qup | 1.1.22 | 在线升级：多地址故障转移版本检查、APK 下载与摘要 / 身份校验 |
| scan | 1.0.13 | 扫码：CameraX + ML Kit，单码自动 / 多码点选、图片批量识别 |

三库各自独立成仓、独立构建，经 `build_aars.py` 产出 AAR 后随包引入。udb / qup 分别通过 `UdbGate.isNetworkAllowed` / `UpdateGate.isNetworkAllowed` 钩子接入宿主网络闸门，闸门关闭时库内每次请求前即被拦下。集成细节见[udb](/projects/qsc/reference/02-udb.html)、[qup](/projects/qsc/reference/03-qup.html)、[scan](/projects/qsc/reference/04-scan.html)。

## 技术栈

Kotlin + Jetpack Compose，Room + SQLCipher（本地加密），Retrofit（远端），WorkManager（后台任务），MaterialKolor（动态配色），androidx.biometric（应用锁）。完整版本见[依赖页](/projects/qsc/deps.html)。

## 注意事项

::: tip 数据不上传
所有令牌经 Room + SQLCipher 加密保存在本机，不上传任何第三方服务器；云备份是用户主动配置到自己的私有仓库。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 加功能入口 | 按功能分包放对应包，代码入口同步更新开发说明 §3 |
| 改加密链 | 明文永不落盘是硬约束；改 Keystore / SQLCipher 相关须真机回归三条主链路 |
| 改 AAR | 三库独立仓独立构建，改完跑 `build_aars.py` 更新 AAR 与 MD5 清单 |

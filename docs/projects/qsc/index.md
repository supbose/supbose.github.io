---
layout: DocLayout
sidebar: false
title: '青数身份验证器 (qsc)'
tagline: 'Android 动态验证码 App，替代 Google Authenticator，支持加密备份与扫码登录'
tags: [移动端, Android, 安全]
icon: /icons/qsc.png
headerIcon: /icons/qsc-header.png
headerIconLarge: true
iconBg: 'linear-gradient(135deg, rgba(248,81,73,0.22), rgba(248,81,73,0.06))'
github: https://cnb.cool/qingshu.work/Android/qsc
download: https://qsc.us.ci/
website: https://qsc.us.ci/
version: v1.7.20
platform: Android 手机
type: 移动应用
stack: 'Kotlin + Jetpack Compose'
---

## 项目定位

青数身份验证器（包名 `com.qingshu.securitycenter`）是一款本地优先的 Android 身份与隐私守护 App，可替代 Google Authenticator、Microsoft Authenticator 等同类工具：在本机生成一次性验证码用于各类网站的二次验证，并提供扫码确认登录、应用锁、加密备份与在线升级等能力。所有令牌经 Room + SQLCipher 加密保存在本机，不上传任何第三方服务器。

本工程是**单一构建单元**：`app/` 模块直接产出 APK；三个自建库以本地 AAR 形式随包引入——`udb`（云备份存储）、`qup`（在线升级）、`scan`（扫码）。三库各自独立成仓、独立构建，经 `build_aars.py` 产出 AAR 后随包引入。

| 构建单元 | 仓库位置 | 职责 | 独立部署 | 数据落点 |
| --- | --- | --- | --- | --- |
| `app` | 本仓库 `app/` | 令牌管理、扫码登录确认、应用锁、备份、升级、纯本地模式 → APK | 是，直接安装到 Android 手机 | Room + SQLCipher 本机加密库；`.qsc` 备份文件 |
| `udb` AAR | 独立仓库，本地 AAR 引入 | 云备份存储：GitHub / Gitee 私有仓库 contents API、写入队列、后台同步 | 否，随 app 打包；可独立构建 | 远端私有 Git 仓库 |
| `qup` AAR | 独立仓库，本地 AAR 引入 | 在线升级：多地址故障转移、APK 下载与摘要 / 身份校验 | 否，随 app 打包；可独立构建 | 升级 APK 与版本元数据 |
| `scan` AAR | 独立仓库，本地 AAR 引入 | 扫码：CameraX + ML Kit，单码自动 / 多码点选、图片批量识别 | 否，随 app 打包；可独立构建 | 无持久数据 |

整套文档按使用场景拆成四类专题（13 篇），另设文档中心做总索引、依赖页列全部第三方库、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [qsc 文档中心](/projects/qsc/README.html) |
| 使用指南 | 令牌管理、扫码登录、备份与设置、隐藏功能 | [01 日常使用](/projects/qsc/guide/01-daily-use.html) |
| 参考手册 | 构建配置、三个 AAR 库集成、配置注入与查看 | [01 构建配置](/projects/qsc/reference/01-build-config.html) |
| 部署运维 | 构建、AAR 维护、发布与产物分发 | [01 构建与发布](/projects/qsc/deploy/01-build-and-release.html) |
| 开发维护 | 架构、库设计、排障、测试与质量护栏 | [01 架构与模块](/projects/qsc/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/qsc/license/PROJECT_NOTICE.html) |

## 整体架构

```text
【手机本机】qsc APK（app/ 单一构建单元）
   UI            Jetpack Compose + MaterialKolor 动态配色
   DI            AppContainer 手动构造单例图（不引入 Hilt）
   令牌          TOTP / HOTP / Steam → Room + SQLCipher（AndroidKeyStore 派生口令）
   应用锁        ProcessLifecycleOwner + 全屏不透明 AppLockOverlay（双通道解锁）
   网络闸门      NetworkGate 按 NetFeature 拦截（UPDATE_CHECK / APK_DOWNLOAD / AUTH / CLOUD_BACKUP / GITHUB_AUTH / BACKUP_CHECK）
      ├─ 云备份  → udb AAR 1.1.18 → GitHub / Gitee 私有仓库（写入队列 + WorkManager 同步）
      ├─ 在线升级 → qup AAR 1.1.26 → 多地址故障转移 + 摘要 / 身份三重校验 → 模态升级抽屉
      └─ 扫码登录 → scan AAR 1.0.13 → CameraX + ML Kit，单码自动确认 / 多码点选
   【数据落点】Room + SQLCipher 本机库 | .qsc 备份（PBKDF2-SHA256 + AES-GCM） | 无任何第三方服务端令牌存储
```

三个 AAR 各自独立成仓、独立构建，`build_aars.py` 产出后以本地 AAR 引入；udb / qup 分别通过 `UdbGate.isNetworkAllowed` / `UpdateGate.isNetworkAllowed` 钩子接入宿主网络闸门，闸门关闭时库内请求前即被拦下。令牌刷新的四层防护链与本地加密四层链详见[架构与模块](/projects/qsc/dev/01-architecture.html)。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 本地构建 APK</div>
    <div class="value">在仓库根执行 <code>assemble</code> 相关 Gradle 任务产出 APK，版本号取自 <code>gradle.properties</code> 的 <code>QSC_VERSION_NAME</code>。命令与 ABI 策略见 <a href="/projects/qsc/deploy/01-build-and-release.html">构建与发布</a>。</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 维护三个 AAR</div>
    <div class="value">udb / qup / scan 各自独立仓库构建，由 <code>build_aars.py</code> 产出 AAR 后放入 app 的 libs 目录随包发布；升级库改动必须回归模态抽屉与校验链。</div>
  </div>
</div>

### 首次使用

1. **安装**：安装 APK 后冷启动即进入应用锁，先用系统验证或应用锁密码解锁，验证方式是能看到令牌首页。
2. **录入**：在令牌首页点添加，扫码 / 粘贴 `otpauth://` / 手动 Base32 三种方式任选其一；出码即完成二次验证的本地配置。见[日常使用](/projects/qsc/guide/01-daily-use.html)。
3. **扫码登录**：在 PC 端发起登录，App 内进入扫一扫，确认 `origin` 域名白名单与二次确认页后再同意；绝不自动确认，见[扫码登录确认](/projects/qsc/guide/02-scan-login.html)。
4. **备份**：设置中开启加密备份并按提示设置密码，导出 `.qsc` 文件；换机凭密码恢复，见[日常使用](/projects/qsc/guide/01-daily-use.html)。

## 注意事项

::: warning 版本口径
版本号唯一来源是 `gradle.properties` 的 `QSC_VERSION_NAME`（当前 `1.7.20`），`versionCode` 由它派生（major×10000 + minor×100 + patch）。仓库 `package.json` 的 `version`（`1.7.42`）与 CHANGELOG 最新条目是发版 Tag 系列，APK 版本仍以 Gradle 属性为准；三个 AAR 各有独立版本（udb 1.1.18 / qup 1.1.26 / scan 1.0.13），不互相覆盖。
:::

::: tip 许可
本项目以 **Apache-2.0** 发布（仓库 `LICENSE` / `NOTICE` / `package.json` / 开发说明一致），图标取自源码 `qsc/icon/` 的真实藏青盾品牌标识；详见[开源协议与声明](/projects/qsc/license/PROJECT_NOTICE.html)。
:::

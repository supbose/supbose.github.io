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

## 介绍

青数安全中心（包名 `com.qingshu.securitycenter`）是一款本地优先的 Android 身份与隐私守护 App，可替代 Google Authenticator、Microsoft Authenticator 等同类工具：在本机生成一次性验证码用于各类网站的二次验证，并提供扫码确认登录、应用锁、加密备份与在线升级等能力。所有令牌经 Room + SQLCipher 加密保存在本机，不上传任何第三方服务器。

本工程是**单一构建单元**：`app/` 模块直接产出 APK；三个自建库以本地 AAR 形式随包引入——

- **udb**（`libs/udb-release.aar`）：云备份存储库，负责令牌备份到 GitHub / Gitee 私有仓库的存储层
- **qup**（`libs/qup-release.aar`）：在线升级库，负责版本检查、APK 下载与安装校验
- **scan**（`libs/scan-release.aar`，包名 `com.qingshu.scan`）：自建扫码库，封装 CameraX + ML Kit 的扫码能力

三库各自独立成仓、独立构建，经 `build_aars.py` 产出 AAR 后随包引入：

| 子项目 | 说明 | 文档 |
|---|---|---|
| udb | 云备份存储库：GitHub / Gitee 私有仓库 contents API、写入队列与后台同步 | [云备份存储库](/projects/qsc/udb.html) |
| qup | 在线升级库：多地址故障转移版本检查、APK 下载与摘要 / 身份校验 | [在线升级库](/projects/qsc/qup.html) |
| scan | 自建扫码库：CameraX + ML Kit，单码自动 / 多码点选、图片批量识别 | [自建扫码库](/projects/qsc/scan.html) |

App 源码按功能分包：`totp`（Base32 / TOTP / HOTP / SteamTotp / otpauth URI 解析）、`backup`（加密备份与仓库同步）、`auth`（应用锁与生物识别）、`ui/scan`（扫码登录与安全守卫）、`floating`（悬浮入口前台服务）、`settings`（纯本地模式开关）、`network`（网络闸门）、`data`（Room + SQLCipher 本地存储与 Retrofit 远端访问）。

## 核心特性

- **打开即出码** — TOTP / HOTP / Steam 三种验证码格式在本机生成，不需要登录也不需要联网；TOTP 每 30 秒刷新，HOTP 手动触发计数器 +1，Steam 为固定 30 秒字母码
- **多种录入方式** — 扫码、粘贴 `otpauth://` 链接、手动输入 Base32 密钥，重复令牌自动去重
- **应用锁** — 系统生物识别（`androidx.biometric`）+ 应用锁密码（PBKDF2 120,000 次迭代）双通道，进程级全屏遮挡，验证通过前任何内容不可见
- **加密备份** — 本机加密 `.qsc` 文件导出，或经 udb 同步到自建 GitHub / Gitee 私有仓库；恢复按密钥去重合并
- **扫码登录确认** — 手机确认 PC 端扫码登录请求，`QrLoginSecurity` 做域名白名单校验（防钓鱼中继），会话 120 秒过期
- **在线升级** — 经 qup 自动 / 手动检查更新，多地址故障转移，release 包强制 APK 摘要比对、包名校验与签名校验
- **纯本地模式** — `LocalOnlyPrefs` + `NetworkGate` 一键关闭全部网络功能，只保留本地出码
- **悬浮入口** — `FloatingEntryService` 前台服务（specialUse 类型），最小化后在状态栏附近常驻防护状态入口
- **多主题与多语言** — MaterialKolor 从种子色生成整套 Material 3 明暗配色；简体中文 / English（AppCompat 应用级语言切换）
- **防截屏与剪贴板自清** — 令牌页开启窗口安全标志（截图 / 录屏为黑屏）；验证码复制后 30 秒自动从剪贴板清除

## 使用场景

- 为重要账号开启二次验证，替代短信验证码、防 SIM 卡劫持
- 一台手机集中管理数十个网站的动态码，全程离线可用
- PC 端扫码登录时用手机免密确认，来源不在白名单的钓鱼请求直接拒绝
- 换手机 / 重装前导出 `.qsc` 加密备份，或绑定私有仓库多设备同步
- 高隐私诉求场景开启纯本地模式，仅保留本机功能

## 快速上手

**环境要求**：JDK 21 工具链（Gradle 自动探测 / foojay 下载，字节码目标 17）、Android SDK（compileSdk 36）、NDK r28c（`28.2.13676358`）。

```bash
# 调试构建（qsc 仓库根目录）
./gradlew assembleDebug

# 发布构建（默认未签名；gradle.properties 配齐 QSC_KEYSTORE_* 四项则自动签名）
./gradlew assembleRelease

# 真机验证包：走 release 同款 R8 混淆规则，但用 debug 签名可直接 adb install
./gradlew installMinifiedDebug

# 开源许可清单校验（已挂到 check 任务）
./gradlew checkLicenses
```

三个 AAR 库的产物由根目录 `build_aars.py` 统一构建并维护 MD5 清单：

```bash
python build_aars.py                    # udb / qup / scan 全打 + 覆盖 app/libs/ + 更新 MD5SUMS.md5
python build_aars.py --lib udb,qup      # 只打指定库
python build_aars.py --check            # 仅校验现有 AAR 与 MD5SUMS.md5
python scripts/package_release.py       # 发布打包：升版本 + 同步配置 + 构建 release APK + 生成 version.json
```

**日常使用**：安装后打开「令牌」页 → 点「+」扫码或粘贴 `otpauth://` 链接录入 → 验证码自动刷新，轻点卡片复制（30 秒后自动清除）→ 在「我的」中开启应用锁、配置云备份或检查更新。

## 配置

构建参数集中在 `gradle.properties`（可被命令行 `-P<KEY>=...` 临时覆盖），发版前只需改配置、不动构建脚本：

| 属性 | 默认值 | 用途 |
| --- | --- | --- |
| `QSC_BASE_URL` | 内网联调地址 | 后端 API 地址（登录 / 扫码白名单等） |
| `QSC_VERSION_NAME` | `1.7.20` | 版本名单一事实源，`versionCode` 由它派生（major×10000 + minor×100 + patch） |
| `QSC_UPDATE_SERVER_URLS` | qsc.us.ci / GitHub Pages / CDN 三地址 | qup 版本检查地址列表，按序故障转移 |
| `QSC_OFFICIAL_SITE_URL` | 官方下载页 | 所有更新地址不可用时前台引导入口 |
| `QSC_CDN_BASE_URL` | `https://qsc.cdn.qcsm.ltd/down/` | 相对 downloadUrl 拼接为完整下载地址，支持多地址 |
| `QSC_GITHUB_API_URL` / `QSC_GITEE_API_URL` | 官方公开 API | 云备份令牌预检基地址 |
| `QSC_REQUIRE_HTTPS` | `false` | 置 true 则 release 构建强制 https 并禁止明文流量 |
| `QSC_UPDATE_CHECK_INTERVAL_HOURS` 等 4 项 | 24 / true / true / true | qup 行为开关（检查间隔 / 强制升级 / 后台检查 / 仅 WiFi 下载） |
| `QSC_DEBUG_UPDATE_*` 3 项 | true | 升级安全校验开关，**仅 debug 变体生效**，release / minifiedDebug 编译期硬锁 true |
| `QSC_KEYSTORE_*` 4 项 | 未配置 | 提供完整四项则 release 自动签名 |

所有 URL 类属性在构建期做形状校验（`^https?://`），坏地址直接构建失败、绝不进包。

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsc/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>备份密码忘了怎么办？</h4>
    <p>备份密码是唯一解密钥匙，不保存在远端、无任何找回手段，遗忘后对应备份永久无法解密。建议导出后立刻试恢复一次验证可用性。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 release 包关不掉升级安全校验？</h4>
    <p>requireChecksum / verifyApkIdentity / verifyApkSignature 三项在 release 与 minifiedDebug 变体编译期硬锁 true，任何属性都关不掉——关掉任意一项等于允许安装未经摘要比对 / 包名校验 / 签名校验的 APK。内网联调请改用 debug 变体的 <code>QSC_DEBUG_UPDATE_*</code> 属性。</p>
  </div>
  <div class="faq-item">
    <h4>APK 只包含 arm64-v8a？</h4>
    <p>是的，P0 包体积优化仅打包 64 位真机 ABI（剔除 armeabi-v7a 约 4.1 MB 与 x86 模拟器 ABI）。代价是放弃仅 32 位的旧机（Android 8–10 的 32 位设备）。</p>
  </div>
  <div class="faq-item">
    <h4>新增 / 升级依赖有什么约束？</h4>
    <p>必须同步更新「开源许可」页清单：先跑 <code>python scripts/gen_licenses.py</code> 重新生成 ThirdPartyLicenses.kt 并提交，否则 <code>./gradlew checkLicenses</code>（已挂在 check 任务上）会直接构建失败。</p>
  </div>
  <div class="faq-item">
    <h4>纯本地模式的影响？</h4>
    <p>开启后更新检查 / 下载、登录 / 注册 / 扫码确认、云端备份停止；令牌增删改出码、应用锁、本机 .qsc 备份正常。这是应用层限制，不影响设备上其它应用。</p>
  </div>
</div>

<p class="tip tip-qsc">⚠️ 密钥即凭证：删除应用或重装前务必先备份令牌。扫码确认时请核对卡片中的网站是本人主动操作的——来源不在可信白名单的请求会被直接拒绝。</p>

---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: 'assemble 命令、AAR 维护、发布前检查清单、ABI 与签名策略'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Gradle + JDK 21 + Android SDK 36'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 是单一 app 构建单元 + 三个自建 AAR 库（udb / qup / scan）。构建需要 JDK 21（Gradle toolchain 声明 `languageVersion = 21`，字节码目标 17，缺失经 foojay resolver 自动下载，不依赖 `org.gradle.java.home`）、Android SDK（compileSdk 36）、NDK r28c（`28.2.13676358`）。本篇把构建命令、AAR 维护、发布检查清单与签名策略写全。

## 核心特性

- app 模块直接产出 APK；三个 AAR 库各自独立成仓、独立构建。
- `build_aars.py` 统一构建 AAR 并维护 MD5 清单；产物名映射（库产出 `qingshu-scan-release.aar`，复制时改名为 `app/libs/scan-release.aar`）。
- 协议策略：默认 http / https 均可用于 release（放行明文，适配内网 / 私有化）；`QSC_REQUIRE_HTTPS=true` 则强制 https 且禁明文。

## 使用场景

- 本地调试：`assembleDebug` + 命令行覆盖后端地址。
- 真机验证包：`installMinifiedDebug`（release 同款 R8 + debug 签名，可直接 adb install）。
- 正式发版：`package_release.py` 升版本 + 同步配置 + 构建 + 生成 version.json。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| JDK | 21（toolchain 自动探测 / 下载），字节码目标 17 |
| Android SDK | compileSdk 36；minSdk 26（Android 8.0） |
| NDK | r28c（`28.2.13676358`），16KB 页面对齐在 AGP package 阶段解决 |
| 后端 | 默认 qingshu 监听 61100 / 61101；联调地址需可达 |

### 构建命令

```bash
# 调试构建（qsc 仓库根目录）；后端地址二选一：改 gradle.properties 的 QSC_BASE_URL，
# 或命令行覆盖：./gradlew assembleDebug -PQSC_BASE_URL="http://10.0.2.2:61101/api/v1/"
./gradlew assembleDebug

# 发布构建（默认未签名；配齐 QSC_KEYSTORE_* 四项则自动签名产出可安装 app-release.apk）
./gradlew assembleRelease
./gradlew assembleRelease -PQSC_REQUIRE_HTTPS=true     # 严格：强制 https + 禁明文

# 真机验证包：release 同款 R8 混淆 + debug 签名，可直接 adb install
./gradlew installMinifiedDebug

# 开源许可清单校验（已挂到 check 任务）
./gradlew checkLicenses
```

真机联调可用 `adb reverse tcp:61101 tcp:61101` 转发；模拟器中 `10.0.2.2` 即宿主机。

### AAR 维护

```bash
python build_aars.py                    # udb / qup / scan 全打 + 覆盖 app/libs/ + 更新 MD5SUMS.md5
python build_aars.py --lib udb,qup      # 只打指定库
python build_aars.py --check            # 仅校验现有 AAR 与 MD5SUMS.md5
```

### 发布打包

```bash
python scripts/package_release.py       # 升版本 + 同步配置 + 构建 release APK + 生成 version.json
```

服务端 `version.json` 必须与 `QSC_VERSION_NAME` 同规则（versionCode 派生 `major × 10000 + minor × 100 + patch`）。从 main 直接发版须显式指定版本名，否则 versionCode 低于线上导致 Play 单调门槛与自升级链路失效。

### 发布前检查清单

| 项 | 位置 | 要求 |
| --- | --- | --- |
| 后端地址 | `QSC_BASE_URL` | 默认内网开发地址，**必须改为生产地址** |
| 明文流量 | `QSC_REQUIRE_HTTPS` | 默认放行；严格场景置 true |
| 扫码白名单 | `res/values/config.xml` → `qr_trusted_origins` | 生产环境显式追加可信域名（逗号分隔） |
| 升级地址 | `QSC_UPDATE_SERVER_URLS` | 有序数组首个为主，须 https；支持 `[主,备1,备2]` 故障转移 |
| 官方下载页 | `QSC_OFFICIAL_SITE_URL` | 所有检查地址不可达时引导前往 |
| 应用版本 | `QSC_VERSION_NAME` | versionCode 自动派生；服务端 version.json 同步 |
| GitHub 授权 | `res/values/strings.xml` → `github_oauth_client_id` | 留空隐藏「浏览器授权」，仅走 PAT |
| 代码混淆 | `app/build.gradle.kts` → `release.isMinifyEnabled` | 已开启 R8，发版留档 `mapping.txt` |
| 开源许可 | `scripts/gen_licenses.py` | 依赖变动必须重跑生成，提交前钩子与 checkLicenses 校验 |
| 发布签名 | `QSC_KEYSTORE_*` | 提供则 release 自动签名；口令勿提交仓库 |

## 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 编译 | `./gradlew assembleDebug` | BUILD SUCCESSFUL，APK 生成 |
| 许可校验 | `./gradlew checkLicenses` | 通过（依赖变动已重生成清单） |
| AAR 完整 | `python build_aars.py --check` | 现有 AAR 与 MD5SUMS 一致 |
| 安装 | `adb install` 真机 | 能安装、冷启动进入应用锁 / 令牌页 |

## AAR 的构建与改名链路

qsc 本身是单一 app 构建单元，但依赖三个独立成仓的 AAR（udb / qup / scan）。发版前必须先更新 AAR：

```text
各 AAR 仓库独立构建
   ├─ udb → udb-release.aar
   ├─ qup → qup-release.aar
   └─ scan → qingshu-scan-release.aar
      │
      ▼
build_aars.py
   ├─ 复制到 app/libs/ 并改名
   │    qingshu-scan-release.aar → scan-release.aar
   │    （udb/qup 通常原名或按需改名）
   └─ 生成 / 更新 MD5 清单
      │
      ▼
app/build.gradle 以本地 AAR 依赖引入
```

**改名是坑点**：scan 库的产物名与 app 里的文件名不一致，靠 `build_aars.py` 的中间改名衔接。手工拷贝时若忘了改名，Gradle 找不到 `scan-release.aar` 会直接构建失败（好排查）；若拷了旧 AAR 却没更新 MD5 清单则更隐蔽——跑 `build_aars.py` 而不是手工复制。

## 版本号的单一事实源

- app 版本名：`QSC_VERSION_NAME`（gradle.properties），`versionCode` 由它派生（`major×10000 + minor×100 + patch`）
- 三个 AAR 各有独立版本（udb 1.1.17 / qup 1.1.22 / scan 1.0.13），各自仓库维护
- qup 的 `UpdateConfig` 版本检查用 `longVersionCode` 全程 Long 对齐——所以 versionCode 的计算规则不能改，改了会导致升级判断错乱

## 发版前的安全校验清单

| 检查 | 为什么 |
| --- | --- |
| 三项升级校验 release 硬锁 true | 防止调试期关掉的校验混进发布包 |
| URL 类属性全部 `^https?://` | 坏地址构建期就失败，不进包 |
| 签名四项完整 | 部分提供会导致缺签名包 |
| 三个 AAR 版本与 MD5 清单一致 | 防止旧库混进 |
| `QSC_REQUIRE_HTTPS=true`（生产建议） | release 强制 https + 禁明文流量 |
| 纯本地模式开关符合目标用户 | 默认联网 vs 纯本地是产品决策 |

构建产物是 release 变体；minifiedDebug 的安全校验与 release 同样硬锁 true，只有纯 debug 变体能通过 `QSC_DEBUG_UPDATE_*` 放宽。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>APK 只包含 arm64-v8a？</h4>
    <p>是的，P0 包体积优化仅打包 64 位真机 ABI（剔除 armeabi-v7a 约 4.1 MB 与 x86 模拟器 ABI）。代价是放弃仅 32 位的旧机（Android 8–10 的 32 位设备）。</p>
  </div>
  <div class="faq-item">
    <h4>新增依赖有什么约束？</h4>
    <p>须先跑 <code>python scripts/gen_licenses.py</code> 重新生成 ThirdPartyLicenses.kt 并提交，否则 <code>./gradlew checkLicenses</code>（挂在 check 任务）直接失败。</p>
  </div>
  <div class="faq-item">
    <h4>16KB 页面对齐怎么做？</h4>
    <p>NDK r28c 在 AGP package 阶段解决（与 targetSdk 无关）；<code>armeabi-v7a/libbarhopper_v3.so</code> 为 ML Kit 上游预编译 <code>0x1000</code>，非上架阻塞项。</p>
  </div>
</div>

配置字段全表见[构建配置](/projects/qsc/reference/01-build-config.html)。

---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: '青数身份验证器各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/qsc/'
icon: /icons/qsc.png
---

本页汇总青数身份验证器四个构建单元（App 主体与 udb / qup / scan 三个随包引入的本地 AAR 库）的第三方依赖清单。口径：版本逐字取自各模块 build.gradle / lockfile；协议为 SPDX 标识；udb / qup / scan 为本地 AAR（Apache-2.0，用户确认口径）。

## App 主体

#### 本地 AAR 依赖（自建库，`app/libs/`）

| 库 | 产物 | 大小 | MD5 | 协议 | 用途 |
| --- | --- | --- | --- | --- | --- |
| udb | `udb-release.aar` | 201,548 B | `7994572263398a2ac9431a88104bc469` | Apache-2.0（本地 AAR） | 云备份存储库（GitHub / Gitee 私有仓库） |
| qup | `qup-release.aar` | 150,112 B | `b4f92d979cd9b91c000bca52396bfd28` | Apache-2.0（本地 AAR） | 在线升级库（版本检查 / 下载 / 安装校验） |
| scan | `scan-release.aar` | 48,238 B | `a052c36314f1690d5c3f8ec034ddea02` | Apache-2.0（本地 AAR） | 自建扫码库（`com.qingshu.scan`，封装 CameraX + ML Kit） |

> AAR 不携带 pom 传递依赖，库所需外部依赖已在 app 依赖块手动补齐（见下表标注）。
>
> AAR 版本：udb `1.1.18`（`package.json` 真源，2026-12-19 切换到自管 Keystore 加密存储）、qup `1.1.26`（`package.json` 真源）、scan `1.0.13`。大小与 MD5 取自 2026-12-20 工作区 `app/libs/` 实际文件；源码里的 `MD5SUMS.md5` 仍是旧值（qup 旧 MD5 `38e5dba0…`、udb 旧 MD5 `0c6b3d36…`），发版前须由 `build_aars.py` 重生成后再 `--check`，否则校验会不一致。
>
> **security-crypto 已移除**：2026-12 起 udb `TokenStore`、qup `SecureConfigStorage` 与宿主 `BackupSecrets` 均改为自管 AndroidKeyStore + AES/GCM，不再需要 `androidx.security:security-crypto` 与 `com.google.crypto.tink:tink-android` 补齐依赖。因此本页直接依赖表不再列这两项；本地加密四层链（Keystore → DB 口令 → SQLCipher → Room）不变。

#### 直接依赖（`app/build.gradle.kts`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| androidx.core:core-ktx | 1.18.0 | Apache-2.0 | AndroidX 核心扩展 |
| androidx.lifecycle:lifecycle-runtime-ktx / process / viewmodel-compose | 2.10.0 | Apache-2.0 | 生命周期；ProcessLifecycleOwner 驱动全局应用锁（自带旋转屏去抖） |
| androidx.compose:compose-bom（ui / ui-graphics / ui-tooling-preview / material3） | 2026.06.00 | Apache-2.0 | Compose UI 与 Material 3（BOM 解析到 Compose 1.11.3 线） |
| com.materialkolor:material-kolor | 2.0.0 | MIT | 从种子色生成整套 Material 3 明暗配色 |
| androidx.fragment:fragment | 1.9.0 | Apache-2.0 | BiometricPrompt 宿主依赖 |
| androidx.activity:activity-compose | 1.13.0 | Apache-2.0 | Compose 与 Activity 集成 |
| androidx.appcompat:appcompat | 1.7.0 | Apache-2.0 | 应用级国际化载体（`setApplicationLocales` + autoStoreLocales，API 26–32） |
| androidx.navigation:navigation-compose | 2.9.8 | Apache-2.0 | 页面导航 |
| org.jetbrains.kotlinx:kotlinx-coroutines-android / play-services | 1.11.0 | Apache-2.0 | 协程 |
| com.squareup.retrofit2:retrofit / converter-moshi | 2.11.0 | Apache-2.0 | REST 客户端与 Moshi 转换器 |
| com.squareup.okhttp3:okhttp / logging-interceptor | 4.12.0 | Apache-2.0 | HTTP 层与日志拦截 |
| com.squareup.moshi:moshi / moshi-kotlin | 1.15.1 | Apache-2.0 | JSON 序列化 |
| androidx.room:room-runtime / room-ktx / room-compiler(KSP) | 2.8.5 | Apache-2.0 | 本地数据库（2.7+ 才兼容 KSP2） |
| net.zetetic:sqlcipher-android | 4.17.0 | BSD-3-Clause | 数据库加密（原 android-database-sqlcipher 的官方继任者，支持 16KB 页设备；Community Edition，商业版另售） |
| androidx.biometric:biometric | 1.2.0-alpha05 | Apache-2.0 | 生物识别应用锁（修复 1.1.0 弹窗取消后无法重新验证的问题） |
| com.google.mlkit:barcode-scanning | 17.3.0 | Apache-2.0 | 二维码识别 |
| androidx.camera:camera-core / lifecycle / view / camera2 | 1.6.2 | Apache-2.0 | 相机预览与取流 |
| org.jetbrains.kotlinx:kotlinx-serialization-json | 1.6.3 | Apache-2.0 | udb / qup AAR 补齐：JSON 序列化 |
| androidx.datastore:datastore-preferences | 1.1.1 | Apache-2.0 | udb / qup AAR 补齐：偏好存储 |
| androidx.work:work-runtime-ktx | 2.9.1 | Apache-2.0 | udb / qup AAR 补齐：后台任务（备份防抖同步、升级后台检查） |

#### 关键传递依赖与构建插件

| 项 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| AGP（com.android.application） | 8.11.2 | Apache-2.0 | Android 构建插件（上限约束：要求 compileSdk ≤ 36） |
| Kotlin（android / compose 插件） | 2.2.21 | Apache-2.0 | 语言与 Compose 编译器 |
| KSP 插件 | 2.2.21-2.0.5 | Apache-2.0 | Room 注解处理（KSP2 引擎） |
| Compose UI / Material 3 | 1.11.3 线 | Apache-2.0 | 由 compose-bom 2026.06.00 统一解析 |
| NDK | 28.2.13676358 (r28c) | Apache-2.0 | 16KB 页面对齐（AGP package 阶段处理） |

#### 测试依赖（不进 release 运行时）

JUnit 4.13.2、Robolectric 4.17（JVM 上跑真 Room）、kotlinx-coroutines-test 1.11.0、androidx.test core-ktx 1.7.0、work-testing 2.9.1、Compose UI Test（BOM 2026.06.00）；设备测试：androidx.test.ext:junit 1.2.1、runner 1.6.2（覆盖 AndroidKeyStore 与 SQLCipher native 层）。

## udb 云备份库

库自身协议 **Apache-2.0**。qsc 以本地文件依赖 `app/libs/udb-release.aar` 引入（非 Maven 坐标）。

#### 直接依赖（`build.gradle.kts`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| com.squareup.okhttp3:okhttp | 4.12.0 | Apache-2.0 | contents API 与 OAuth 请求的 HTTP 层 |
| org.jetbrains.kotlinx:kotlinx-coroutines-android | 1.11.0 | Apache-2.0 | 全部 `suspend` API 的协程基础 |
| org.jetbrains.kotlinx:kotlinx-serialization-json | 1.6.3 | Apache-2.0 | 配置与 API 响应 JSON 解析 |
| androidx.datastore:datastore-preferences | 1.1.1 | Apache-2.0 | DataStoreDriver 本地驱动 |
| androidx.work:work-runtime-ktx | 2.9.1 | Apache-2.0 | UdbSyncWorker 后台同步 |

#### 关键传递依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| com.squareup.okio:okio | 3.6.0 | Apache-2.0 | okhttp IO 层 |
| org.jetbrains.kotlinx:kotlinx-coroutines-core | 随上 | Apache-2.0 | 协程核心 |
| com.google.guava:listenablefuture | 1.0 | Apache-2.0 | work-runtime 的异步基元 |

#### 构建插件与测试依赖

AGP 8.11.2、Kotlin 2.2.21（serialization 插件同版）、Gradle 8.13（wrapper，腾讯云镜像）——均 Apache-2.0。测试：JUnit 4.13.2（EPL-1.0）、kotlinx-coroutines-test 1.11.0；设备测试：androidx.test ext-junit 1.2.1、runner 1.6.2、core-ktx 1.7.0（均 Apache-2.0），不进 AAR 运行时。

## qup 升级库

库自身协议 **Apache-2.0**。qsc 以本地文件依赖 `app/libs/qup-release.aar` 引入（非 Maven 坐标）。

#### 直接依赖（`build.gradle.kts`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| com.squareup.okhttp3:okhttp | 4.12.0 | Apache-2.0 | 版本检查与 APK 下载 |
| org.jetbrains.kotlinx:kotlinx-serialization-json | 1.6.3 | Apache-2.0 | version.json 解析 |
| org.jetbrains.kotlinx:kotlinx-coroutines-android | 1.11.0 | Apache-2.0 | 下载 Flow 与挂起检查 |
| androidx.datastore:datastore-preferences | 1.1.1 | Apache-2.0 | 待处理升级 / 忽略版本持久化 |
| androidx.work:work-runtime-ktx | 2.9.1 | Apache-2.0 | 后台周期版本检查 |
| androidx.core:core-ktx | 1.18.0 | Apache-2.0 | FileProvider 等 AndroidX 基础 |

#### 关键传递依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| com.squareup.okio:okio | 3.6.0 | Apache-2.0 | okhttp IO 层 |
| org.jetbrains.kotlinx:kotlinx-coroutines-core | 随上 | Apache-2.0 | 协程核心 |
| com.google.guava:listenablefuture | 1.0 | Apache-2.0 | work-runtime 异步基元 |

#### 构建插件与测试依赖

AGP 8.11.2、Kotlin 2.2.21（serialization 插件同版）、Gradle 8.13（wrapper，腾讯云镜像）——均 Apache-2.0。测试：JUnit 4.13.2（EPL-1.0）；设备测试：androidx.test ext-junit 1.2.1、runner 1.6.2、core-ktx 1.7.0（Apache-2.0），不进 AAR 运行时。

## scan 扫码库

库自身协议 **Apache-2.0**。qsc 以本地文件依赖 `app/libs/scan-release.aar` 引入（源产物 `qingshu-scan-release.aar` 复制改名，非 Maven 坐标）。

#### 直接依赖（`build.gradle`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| androidx.camera:camera-core / camera-camera2 / camera-lifecycle / camera-view | 1.6.2（四件同版） | Apache-2.0 | 相机预览、Camera2 取流与生命周期绑定 |
| com.google.mlkit:barcode-scanning | 17.3.0 | Apache-2.0 | 二维码 / 条码识别（bundled 模型，离线可用） |
| androidx.core:core-ktx | 1.18.0 | Apache-2.0 | AndroidX 基础 |
| androidx.appcompat:appcompat | 1.7.0 | Apache-2.0 | AppCompat 基类支持 |
| androidx.lifecycle:lifecycle-runtime-ktx | 2.10.0 | Apache-2.0 | CameraX 生命周期绑定 |

#### 关键传递依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| com.google.mlkit:vision-common / barcode-scanning-common | 随上 | Apache-2.0 | ML Kit 输入图像与公共模型类型 |
| androidx.media3 | 1.9 | Apache-2.0 | camera 组件带入的媒体依赖，minSdk 23 下界来源之一 |
| com.google.guava:listenablefuture / androidx.concurrent | — | Apache-2.0 | CameraX 异步基元 |

#### 构建插件与测试依赖

AGP 8.11.2、Kotlin 2.2.21、Gradle 8.13（wrapper，腾讯云镜像）——均 Apache-2.0。测试：JUnit 4.13.2（EPL-1.0）；设备测试：androidx.test ext-junit 1.2.1、espresso-core 3.6.1（Apache-2.0），不进 AAR 运行时。

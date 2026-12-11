---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: 'assemble 命令、AAR 维护、发布打包与 ABI 策略'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Gradle + JDK 21 + Android SDK 36'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 是单一 app 构建单元 + 三个自建 AAR 库。构建需要 JDK 21（字节码目标 17）、Android SDK（compileSdk 36）、NDK r28c（`28.2.13676358`）。

## 核心特性

- app 模块直接产出 APK；三个 AAR 库各自独立成仓、独立构建
- `build_aars.py` 统一构建 AAR 并维护 MD5 清单

## 快速上手

### 构建命令

```bash
# 调试构建（qsc 仓库根目录）
./gradlew assembleDebug

# 发布构建（默认未签名；gradle.properties 配齐 QSC_KEYSTORE_* 四项则自动签名）
./gradlew assembleRelease

# 真机验证包：release 同款 R8 混淆 + debug 签名，可直接 adb install
./gradlew installMinifiedDebug

# 开源许可清单校验（已挂到 check 任务）
./gradlew checkLicenses
```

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

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>APK 只包含 arm64-v8a？</h4>
    <p>是的，P0 包体积优化仅打包 64 位真机 ABI（剔除 armeabi-v7a 约 4.1 MB 与 x86 模拟器 ABI）。代价是放弃仅 32 位的旧机（Android 8–10 的 32 位设备）。</p>
  </div>
  <div class="faq-item">
    <h4>新增依赖有什么约束？</h4>
    <p>必须同步更新「开源许可」页清单：先跑 <code>python scripts/gen_licenses.py</code> 重新生成 ThirdPartyLicenses.kt 并提交，否则 <code>./gradlew checkLicenses</code>（已挂在 check 任务上）会直接构建失败。</p>
  </div>
</div>

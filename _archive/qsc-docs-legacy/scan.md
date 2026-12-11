---
layout: DocLayout
sidebar: false
title: '自建扫码库 (scan)'
tagline: 'CameraX + ML Kit 扫码封装：单码自动 / 多码点选策略、检测框叠加层、导入图片批量识别'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + CameraX + ML Kit'
---

## 介绍

自建扫码库仓库为 [cnb.cool/qingshu.work/Android/scan](https://cnb.cool/qingshu.work/Android/scan)，一个可独立构建的 Android Library 模块（namespace `com.qingshu.scan`，Gradle 工程名 `qingshu-scan`，当前版本 **1.0.13**——单一事实源是 `package.json` 的 version，构建期生成 `BuildConfig.SCAN_VERSION`，Kotlin 侧只引用它）。

scan 把 CameraX（预览 + 取流）与 ML Kit（barcode 识别）封装成一个开箱即用的扫码组件：`ScanView` 一个 View 搞定相机预览、检测框叠加与点选交互，`ScanEngine` 可单独用于「导入图片批量识别」等无相机场景。文字 / OCR 识别模式已随 qsc 包体积优化移除，当前聚焦 QR / 条码。

在 [青数安全中心](/projects/qsc/) 中，scan 以本地 AAR 引入——注意产物名映射：库构建产出 `qingshu-scan-release.aar`，qsc 侧 `build_aars.py` 复制时**改名**为 `app/libs/scan-release.aar`。qsc 的扫码登录确认页即建立在它之上。

## 核心特性

- **即插即用的 ScanView**：组合 `PreviewView`（FIT_CENTER）+ `ScanOverlayView` 的 ViewGroup，`setup(options, listener, lifecycleOwner)` 一行启动，`release()` 释放；已实现 `onMeasure`，在 Compose `AndroidView`、wrap_content 等 AT_MOST 父容器下不会塌缩为 0 尺寸
- **两种选择策略**：`SINGLE_AUTO`——画面恰好 1 个码时稳定后自动确认，**不绘制检测框**（单码无需点选，框只会遮挡预览、误导用户去「对准框」）；≥2 个码才画框点选。`ALWAYS_TAP`——从不自动确认，单码也画框。判定收敛在纯函数 `shouldDrawOverlay(policy, count)`，JVM 单测直接覆盖
- **多码候选缩略卡行**：检测框 ≥2 时取景框下方浮出候选卡（46dp 圆角卡 + QR 图形 + 序号角标），点击即点选；码位上只画描边框、**不绘制码的明文内容**（避免敏感信息泄漏面）
- **稳定窗口**：一个检测需连续稳定 `stabilityMillis`（默认 250ms）不变才进入策略判定，抑制误触与抖动
- **导入图片批量识别**：`ScanView.importImages(uris)` 不走相机，结果**聚合保序**一次性回调；单张图「解码 → 识别 → 回收」串行在单线程 executor 上，保证同一时刻只有一张 Bitmap 驻留内存（12MP ≈ 48MB，并发即 OOM）
- **引擎生命周期清晰**：`ScanEngine` 提供 `attach / start / stop / destroy`——start/stop 只暂停分析不拆相机；destroy 解绑相机并关闭 ML Kit 客户端，无资源泄漏；分析 / 导入两个线程池可注入（传入即托管，destroy 会 shutdown）
- **可配置项**：`modes`（QR / BARCODE）、`barcodeFormats`（默认仅 `FORMAT_QR_CODE`）、`stabilityMillis`、`lensFacing`（前置扫码场景可传 `LENS_FACING_FRONT`）；`accentColor` / `viewfinderSideDp` 透传叠加层以跟随宿主主题与取景框几何
- **错误必达**：`ScanListener.onError(ScanException)` 是唯一无默认实现的回调——相机初始化失败、识别失败都会到这里，调用方必须处理

## 使用场景

- **qsc 扫码登录确认**（`ui/scan/ScanScreen.kt`）：Compose `AndroidView` 工厂里 `ScanView(context).setup(ScanOptions(modes = setOf(ScanMode.QR), policy = ScanPolicy.SINGLE_AUTO), listener, lifecycleOwner)`，`onRelease = { it.release() }`；取景框样式（240dp 圆角挖空 + 主色四角括号 + 扫描线）由 qsc 宿主侧叠加绘制，不侵入库；`viewfinderSideDp` 与 `accentColor` 由宿主传入对齐自家设计
- **qsc 令牌录入**：扫码添加 TOTP 即读 `otpauth://` 二维码，识别结果交 `totp` 包解析
- **通用场景**：任何需要「实时扫码 + 多码点选 + 相册批量识别」的 App；无相机设备（平板 / 自助终端）亦可安装（库将 camera 声明为 `required="false"`），宿主运行时检查 CameraProvider 可用即可

## 快速上手

### 构建 AAR

环境：Gradle JVM = JDK 21（Gradle 8.13 支持 JDK 17–22，不支持 25），wrapper 已内置。

```bash
# scan 仓库根目录
./gradlew assembleRelease    # 产物 build/outputs/aar/qingshu-scan-release.aar（注意源产物名）
./gradlew testDebugUnitTest  # JVM 单测（ScanOptions 画框判定 / equals-hashCode）
./gradlew connectedAndroidTest  # 设备测试（Overlay 命中/穿透、ScanEngine 生命周期）
```

qsc 侧闭环：`python build_aars.py --lib scan`——脚本按**精确文件名** `qingshu-scan-release.aar` 查找源产物（排除旧 `scan-release.aar` 残留），复制改名为 `app/libs/scan-release.aar` 并更新 MD5 清单。

### 宿主集成

```kotlin
// app/build.gradle.kts —— AAR 不携带 pom，传递依赖须手动补齐（版本对齐 scan 编译版）
dependencies {
    implementation(files("libs/scan-release.aar"))
    implementation("androidx.camera:camera-core:1.6.2")
    implementation("androidx.camera:camera-camera2:1.6.2")
    implementation("androidx.camera:camera-lifecycle:1.6.2")
    implementation("androidx.camera:camera-view:1.6.2")
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
    implementation("androidx.core:core-ktx:1.18.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.10.0")
}
```

清单需 `CAMERA` 权限（库已声明，宿主合并即得）并在运行时申请（API 23+）。

```kotlin
// View / XML 中放置 com.qingshu.scan.view.ScanView，Compose 用 AndroidView 包裹
scanView.setup(
    ScanOptions(
        modes = setOf(ScanMode.QR),
        policy = ScanPolicy.SINGLE_AUTO,
    ),
    object : ScanListener {
        override fun onSelectionChanged(selected: List<ScanResult>) {
            val text = selected.firstOrNull()?.rawValue ?: return
            // 处理确认结果（如 qsc 的扫码登录 / otpauth 录入）
        }
        override fun onError(error: ScanException) { /* 必须处理 */ }
    },
    lifecycleOwner,
)

// 相册批量识别（不走相机）
scanView.importImages(listOf(uri1, uri2, uri3))

// 释放（如 onDestroy / AndroidView onRelease）
scanView.release()
```

无相机 / 不用 ScanView 的场景可直接用引擎：`ScanEngine(context, options, listener)` → `analyzeImage(uri) { results -> ... }` → `destroy()`。

## 配置

`ScanOptions` 字段一览：

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| `modes` | `setOf(QR)` | 识别模式：`QR` / `BARCODE`（TEXT / OCR 已移除） |
| `policy` | `SINGLE_AUTO` | `SINGLE_AUTO` 单码自动确认 / `ALWAYS_TAP` 全部点选 |
| `barcodeFormats` | `[FORMAT_QR_CODE]` | ML Kit 格式白名单 |
| `stabilityMillis` | `250` | 检测稳定窗口 |
| `lensFacing` | `LENS_FACING_BACK` | 摄像头选择，前置传 `LENS_FACING_FRONT` |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsc/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>minSdk 为什么是 23，而 udb / qup 是 24？</h4>
    <p>23 是依赖集倒推出的**真实下界**：CameraX 1.6.2 全家、androidx.core 1.18、lifecycle 2.10 等 28 个库的清单均声明 <code>minSdkVersion 23</code>，宿主低于 23 会在清单合并阶段直接构建失败。刻意不「对齐 24 虚高」。qsc 宿主 minSdk 26，取较高者生效，无冲突。</p>
  </div>
  <div class="faq-item">
    <h4>为什么单码时看不到检测框？</h4>
    <p>设计如此：<code>SINGLE_AUTO</code> 下唯一码会稳定后自动确认，用户无需点选，画框只会遮挡预览并误导用户去「对准框」。需要强制点选（如高安全场景防误扫）请改用 <code>ALWAYS_TAP</code>。</p>
  </div>
  <div class="faq-item">
    <h4>取景框是谁画的？</h4>
    <p>库只画多码检测框与候选缩略卡行；取景框（挖空遮罩、四角括号、扫描线）属宿主 UI——qsc 在 ScanScreen 侧自行叠加，且刻意不做命中测试，不影响库的点选。候选行定位依赖 <code>viewfinderSideDp</code>（默认 240dp 是历史宿主 qsc 的取值，新接入方请显式设置自己的取景框尺寸）。</p>
  </div>
  <div class="faq-item">
    <h4>重复 setup 会泄漏相机吗？</h4>
    <p>不会，<code>ScanView.setup</code> 内部先 destroy 旧引擎再新建（含配置变更重建路径）；但宿主仍须在视图销毁时调用 <code>release()</code>（Compose 用 <code>AndroidView</code> 的 <code>onRelease</code>），否则相机与 ML Kit 客户端随 Activity 泄漏。</p>
  </div>
</div>

<Tip>运行时权限：库声明了 <code>CAMERA</code> 但不会替你申请；无相机设备可安装（<code>uses-feature required=false</code>），调用 <code>setup()</code> 前请检查 CameraProvider 可用性，失败会走 <code>onError</code>。</Tip>

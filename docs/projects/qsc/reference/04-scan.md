---
layout: DocLayout
sidebar: false
title: 'scan 扫码库'
tagline: 'ScanView、单码自动 / 多码点选、图片批量识别与生命周期'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Android Library + CameraX + ML Kit'
---

[← 返回 qsc](/projects/qsc/)

独立 Android Library 模块（namespace `com.qingshu.scan`，工程名 `qingshu-scan`，版本 1.0.13——单一事实源是 `package.json`，构建期生成 `BuildConfig.SCAN_VERSION`）。把 CameraX（预览 + 取流）与 ML Kit（barcode 识别）封装成开箱即用的扫码组件。文字 / OCR 识别模式已随 qsc 包体积优化移除，当前聚焦 QR / 条码。

产物名映射：库构建产出 `qingshu-scan-release.aar`，qsc 的 `build_aars.py` 复制时**改名**为 `app/libs/scan-release.aar`。

## 核心特性

- **即插即用的 ScanView**：组合 `PreviewView`（FIT_CENTER）+ `ScanOverlayView`，`setup(options, listener, lifecycleOwner)` 一行启动、`release()` 释放；已实现 `onMeasure`，在 Compose `AndroidView`、wrap_content 下不塌缩为 0 尺寸
- **两种选择策略**：`SINGLE_AUTO`——画面恰好 1 个码时稳定后自动确认、**不绘制检测框**；≥2 个码才画框点选。`ALWAYS_TAP`——从不自动确认。判定收敛在纯函数 `shouldDrawOverlay(policy, count)`
- **多码候选缩略卡行**：检测框 ≥2 时浮出候选卡（46dp 圆角卡 + QR 图形 + 序号角标），点击即点选；码位只画描边框、**不绘制码的明文内容**
- **稳定窗口**：检测需连续稳定 `stabilityMillis`（默认 250ms）不变才进入策略判定
- **导入图片批量识别**：`ScanView.importImages(uris)` 不走相机，结果聚合保序一次性回调；单张图「解码 → 识别 → 回收」串行在单线程 executor，保证同一时刻只有一张 Bitmap 驻留内存（12MP ≈ 48MB，并发即 OOM）
- **引擎生命周期**：`ScanEngine` 提供 `attach / start / stop / destroy`；分析 / 导入两个线程池可注入
- **可配置项**：`modes`（QR / BARCODE）、`barcodeFormats`（默认仅 `FORMAT_QR_CODE`）、`stabilityMillis`、`lensFacing`、`accentColor` / `viewfinderSideDp`
- **错误必达**：`ScanListener.onError` 是唯一无默认实现的回调，调用方必须处理

## 使用场景

qsc 扫码登录确认页（`ui/scan/ScanScreen.kt`）用 `ScanView(context).setup(ScanOptions(modes = setOf(ScanMode.QR), policy = ScanPolicy.SINGLE_AUTO), listener, lifecycleOwner)`；取景框样式由宿主侧叠加绘制，不侵入库。也用于扫码添加 TOTP 令牌。

## 注意事项

::: tip 单码不画框
单码无需点选，画框只会遮挡预览、误导用户去「对准框」，因此 `SINGLE_AUTO` 下恰好 1 个码时不绘制检测框。
:::
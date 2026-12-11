---
layout: DocLayout
sidebar: false
title: 'qup 在线升级库'
tagline: '多地址故障转移、完整性校验、身份三重校验与升级策略裁决'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Android Library + WorkManager'
---

[← 返回 qsc](/projects/qsc/)

独立 Android Library 模块（namespace `com.qingshu.qup`，版本 1.1.22，minSdk 24 / compileSdk 36 / JVM 17）。为宿主 App 提供完整的 APK 在线升级链路：版本检查 → APK 下载 → 完整性与身份校验；职责边界克制——**不包含安装逻辑**，宿主在 `onDownloadComplete` 回调后自行唤起系统安装器。

## 核心特性

- **多地址故障转移检查**：`serverUrls` 有序列表，瞬时错误额外重试 1 次，非瞬时错误直接切下一地址；全部不可用抛 `AllEndpointsUnavailable`，宿主可引导走官方下载页兜底
- **版本比较全程 Long**：对齐 `longVersionCode`，versionCode 编码 `major × 10000 + minor × 100 + patch`；读不到本地版本号时 **fail-closed** 中止检查
- **带进度下载**：`download(versionInfo): Flow<DownloadProgress>` 每 200ms 发射一次；下载前完成摘要规格解析、HTTPS 校验、WiFi 限制、存储空间预检与历史 APK 清理
- **完整性校验**：`fileSha256` 优先于 `fileMd5`；严格模式下缺摘要 / 占位值 / 格式非法一律在**下载前**拒绝
- **身份三重校验**：`ApkVerifier` 比对**包名 / versionCode / 签名**——签名校验是防服务端或 CDN 被入侵后下发同包名恶意包的最后一道防线，任一失败先删包再抛错
- **升级策略裁决**：`resolveUpdateAction` 统一输出 `SILENT / NOTIFY / DIALOG / FORCE_DOWNLOAD`
- **忽略版本**：`skipVersion` 后该版本及更低不再提示；主动检查传 `checkUpdate(ignoreSkipped = true)` 清记录重弹
- **后台周期检查**：`VersionCheckWorker.schedulePeriodicCheck`（WorkManager，下限 1 小时，KEEP 策略防重复入队）
- **错误双文案**：每个 `UpdateError` 带 `message`（英文技术细节）与 `userMessage`（中文提示）
- **并发护栏**：检查与下载各有 CAS 单飞标记，重复点击不并发跑两个下载流

## 使用场景

qsc 升级初始化由 `ValidatorApp.initQupUpdater` 注入 `UpdateConfig`（字段全部来自 BuildConfig）；发现新版按 `resolveUpdateAction` 裁决——仅 `FORCE_DOWNLOAD` 在 Application 层自动下载，其余交前台页面展示。下载完成后宿主经 FileProvider 唤起系统安装器。

## 注意事项

::: warning 身份校验不可关
摘要只能证明「和服务器上的一致」，证明不了「是你的应用」。release 包的包名 / 签名校验编译期硬锁，无法通过配置关闭。
:::
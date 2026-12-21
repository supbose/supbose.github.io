---
layout: DocLayout
sidebar: false
title: 'qup 在线升级库'
tagline: '多地址故障转移、完整性校验、身份三重校验与升级策略裁决'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Android Library + WorkManager'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

独立 Android Library 模块（namespace `com.qingshu.qup`，版本 1.1.26，minSdk 24 / compileSdk 36 / JVM 17）。为宿主 App 提供完整的 APK 在线升级链路：版本检查 → APK 下载 → 完整性与身份校验；职责边界克制——**不包含安装逻辑**，宿主在 `onDownloadComplete` 回调后自行唤起系统安装器。

本篇是 qsc 参考手册中的库集成篇，只讲 qup 的检查 / 下载 / 校验 API 与升级策略裁决；宿主侧的多地址配置、模态升级抽屉和网络闸门见[架构与模块](/projects/qsc/dev/01-architecture.html)与[构建配置](/projects/qsc/reference/01-build-config.html)。

## 核心特性

- **多地址故障转移检查**：`serverUrls` 有序列表，瞬时错误额外重试 1 次，非瞬时错误直接切下一地址；全部不可用抛 `AllEndpointsUnavailable`，宿主可引导走官方下载页兜底
- **版本比较全程 Long**：对齐 `longVersionCode`，versionCode 编码 `major × 10000 + minor × 100 + patch`；读不到本地版本号时 **fail-closed** 中止检查
- **带进度下载**：`download(versionInfo): Flow<DownloadProgress>` 每 200ms 发射一次；下载前完成摘要规格解析、HTTPS 校验、WiFi 限制、存储空间预检与历史 APK 清理。进度条由宿主 `DownloadProgressBar` 渲染：总长度已知时以 300ms 平滑追赶动画避免「跳一下到 100%」，chunked 响应（`totalBytes=-1`）走循环动画明确「正在下载」
- **备用下载源切换**：宿主 `UpdateViewModel` 长按升级抽屉顶部图标 3 秒在 `ALT_DOWNLOAD_URLS` 间循环切源并立即下载，只改 downloadUrl、保留摘要 / 大小 / 版本与全部校验；下载中长按无效（防单飞护栏冲突）。切源列表默认空 = 入口不存在
- **完整性校验**：`fileSha256` 优先于 `fileMd5`；严格模式下缺摘要 / 占位值 / 格式非法一律在**下载前**拒绝
- **身份三重校验**：`ApkVerifier` 比对**包名 / versionCode / 签名**——签名校验是防服务端或 CDN 被入侵后下发同包名恶意包的最后一道防线，任一失败先删包再抛错
- **升级策略裁决**：`resolveUpdateAction` 统一输出 `SILENT / NOTIFY / DIALOG / FORCE_DOWNLOAD`
- **忽略版本**：`skipVersion` 后该版本及更低不再提示；主动检查传 `checkUpdate(ignoreSkipped = true)` 清记录重弹
- **后台周期检查**：`VersionCheckWorker.schedulePeriodicCheck`（WorkManager，下限 1 小时，KEEP 策略防重复入队）
- **错误双文案**：每个 `UpdateError` 带 `message`（英文技术细节）与 `userMessage`（中文提示）
- **并发护栏**：检查与下载各有 CAS 单飞标记，重复点击不并发跑两个下载流

## 使用场景

qsc 升级初始化由 `ValidatorApp.initQupUpdater` 注入 `UpdateConfig`（字段全部来自 BuildConfig）；发现新版按 `resolveUpdateAction` 裁决——仅 `FORCE_DOWNLOAD` 在 Application 层自动下载，其余交前台页面展示。下载完成后宿主经 FileProvider 唤起系统安装器。

## 升级检查的故障转移链

`serverUrls` 有序列表的检查流程，理解它才能判断"为什么升级检查慢/失败"：

```text
checkUpdate()
   │
   ├─ 读本地 versionCode（读不到 → fail-closed 中止，不冒险）
   │
   ├─ 对 serverUrls[0] 请求版本信息
   │     ├─ 瞬时错误（超时/网络抖动）→ 重试 1 次
   │     └─ 非瞬时错误（4xx/结构错）→ 立即切下一地址
   │
   ├─ serverUrls[1]、[2]... 同样处理
   │
   └─ 全部不可用 → 抛 AllEndpointsUnavailable
         └─ 宿主引导走 QSC_OFFICIAL_SITE_URL 官方下载页
```

"读不到本地版本号就 fail-closed"是安全决策：与其猜版本导致漏升级或错误降级，不如直接中止检查。`versionCode` 编码 `major×10000 + minor×100 + patch`，全程用 Long 对齐 `longVersionCode`，不用字符串比较。

## 下载前的六道预检

`download(versionInfo): Flow<DownloadProgress>` 每 200ms 发射进度，但真正下载前先过六关：

| # | 预检 | 失败处理 |
| --- | --- | --- |
| 1 | 摘要规格解析 | 严格模式缺摘要/占位值/格式非法 → 下载前拒绝 |
| 2 | HTTPS 校验 | 非 https 地址拒绝（`requireHttps`） |
| 3 | WiFi 限制 | 非 WiFi 且配置仅 WiFi → 不下载 |
| 4 | 存储空间预检 | 空间不足拒绝 |
| 5 | 历史 APK 清理 | 清旧包腾空间 |
| 6 | 单飞标记 | CAS 占锁失败说明已有下载在跑，直接返回 |

摘要优先级：`fileSha256` > `fileMd5`。严格模式下缺摘要一律不下载——"没有校验值"不等于"可以不校验"。

## 完整性校验 vs 身份校验

这是两道不同的关，缺一不可：

```text
下载完成的 APK
   │
   ├─ 完整性校验：SHA-256/MD5 与清单比对
   │     └─ 证明「文件和服务器上的一致」
   │        但证明不了「这是你的应用」
   │
   └─ 身份三重校验 ApkVerifier
         ├─ 包名比对
         ├─ versionCode 比对
         └─ 签名比对 ← 防服务端/CDN 被入侵后下发同包名恶意包的最后防线
               │
               └─ 任一失败：先删包，再抛错（不留下可疑 APK）
```

release 包的包名/签名校验编译期硬锁，配置关不掉。摘要校验能挡传输损坏，只有签名校验能挡"看起来一样但签名不同"的替换攻击。

## 升级策略裁决的四种输出

`resolveUpdateAction` 统一裁决，宿主只按输出执行：

| 输出 | 触发 | 宿主行为 |
| --- | --- | --- |
| `SILENT` | 非强制、可静默 | 后台下载，不打扰用户 |
| `NOTIFY` | 有新版本、非紧急 | 通知栏提示 |
| `DIALOG` | 需用户决定 | 前台弹窗 |
| `FORCE_DOWNLOAD` | 命中 `min_version` 门槛 / 强制升级 | Application 层自动下载，用户无法跳过 |

`skipVersion` 后该版本及更低不再提示；主动检查传 `checkUpdate(ignoreSkipped = true)` 清记录重弹。错误对象带双文案：`message`（英文技术细节，给日志）与 `userMessage`（中文提示，给界面）。

::: warning 库不做安装
qup 职责止于下载+校验，不含安装逻辑。宿主在 `onDownloadComplete` 回调后经 FileProvider 唤起系统安装器——所以升级抽屉的模态化（下载中不能误关）由宿主负责。
:::

## 注意事项

::: warning 身份校验不可关
摘要只能证明「和服务器上的一致」，证明不了「是你的应用」。release 包的包名 / 签名校验编译期硬锁，无法通过配置关闭。
:::
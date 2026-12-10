---
layout: DocLayout
sidebar: false
title: '在线升级库 (qup)'
tagline: 'APK 在线升级：多地址故障转移版本检查、带进度下载、摘要与包名 / 版本 / 签名三重校验'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + OkHttp Flow + WorkManager'
---

## 介绍

在线升级库仓库为 [cnb.cool/qingshu.work/Android/qup](https://cnb.cool/qingshu.work/Android/qup)，一个可独立构建的 Android Library 模块（namespace `com.qingshu.qup`，Qingshu Update Provider，当前版本 **1.1.22**，minSdk 24 / compileSdk 36 / JVM 17）。

qup 为宿主 App 提供完整的 APK 在线升级链路：**版本检查 → APK 下载 → 完整性与身份校验**，并负责后台周期检查调度与待处理升级持久化。职责边界很克制——**不包含安装逻辑**：宿主在 `onDownloadComplete` 回调后自行唤起系统安装器。

在 [青数安全中心](/projects/qsc/) 中，qup 以本地 AAR（`app/libs/qup-release.aar`）形式引入，承担自动 / 手动检查更新、多地址故障转移下载与 release 包强制校验的全部升级能力。

## 核心特性

- **多地址故障转移检查**：`serverUrls` 为有序列表（第一个为主地址），按序尝试；每个地址对瞬时错误（连接失败 / 超时）额外重试 1 次，非瞬时错误（HTTP 错误码 / JSON 解析失败）直接切下一地址；全部不可用抛 `AllEndpointsUnavailable`，宿主可据此引导用户走官方下载页兜底
- **版本比较全程 Long**：`getCurrentVersionCodeLong()` 对齐 `longVersionCode`，versionCode 编码规则 `major × 10000 + minor × 100 + patch`（服务端与宿主两端必须一致）；读不到本地版本号时 **fail-closed** 中止检查，绝不带着 -1 比较造成「永远有新版」
- **带进度下载**：`download(versionInfo): Flow<DownloadProgress>`，每 200ms 发射一次进度；下载前依次完成摘要规格解析、HTTPS 校验、WiFi 限制、存储空间预检与历史 APK 清理；下载候选同样支持多 CDN 按序故障转移
- **完整性校验**：`fileSha256` 优先于 `fileMd5`；严格模式（`requireChecksum = true`，默认）下缺摘要 / 占位值（如 `MD5("")`）/ 格式非法一律在**下载前**拒绝，不白下几十 MB；校验不过删包抛错
- **身份三重校验**：下载完成后经 `ApkVerifier` 比对**包名 / versionCode / 签名**——摘要只能证明「和服务器上的一致」，证明不了「是你的应用」；签名校验是防服务端或 CDN 被入侵后下发同包名恶意包的最后一道防线，任一失败先删包再抛错，绝不带病安装
- **升级策略裁决**：`resolveUpdateAction(info, config)` 统一输出 `SILENT / NOTIFY / DIALOG / FORCE_DOWNLOAD`，宿主各处不再各自解释 `isForceUpdate` / `autoUpdate` 两个字段
- **忽略版本**：`skipVersion(versionCode)` 后该版本及更低版本不再提示；用户主动「检查更新」传 `checkUpdate(ignoreSkipped = true)` 清记录重弹，兼顾「不骚扰」与「主动查询必响应」
- **后台周期检查**：`VersionCheckWorker.schedulePeriodicCheck(context, intervalHours)`（WorkManager 周期任务，下限 1 小时，`KEEP` 策略防重复入队）
- **错误双文案**：每个 `UpdateError` 带 `message`（英文技术细节，logcat 定位）与 `userMessage`（中文提示，toast / 弹窗直接展示）；`retryable` 标记只有瞬时故障才值得自动重试
- **并发护栏**：检查与下载各有 CAS 单飞标记（`isChecking()` / `isDownloading()` 供按钮防抖），重复点击不会并发跑两个下载流互相写坏同一个文件
- **宿主注入口**：`UpdateGate.isNetworkAllowed` 联网策略钩子（qsc 纯本地模式）；`SecureConfigStorage` 提供 Keystore 加密的服务端地址 / Token 存储；待处理升级与忽略记录持久化在 DataStore，进程重启后仍可读取

## 使用场景

- **qsc 升级初始化**（`ValidatorApp.initQupUpdater`）：`UpdateConfig` 各字段全部由 BuildConfig 注入（对应 `gradle.properties` 的 `QSC_UPDATE_*` 系列）；`UpdateManager.init(...).setUpdateListener(...)` 注册回调，发现新版按 `resolveUpdateAction` 裁决——仅 `FORCE_DOWNLOAD` 在 Application 层自动下载，其余交前台页面展示
- **qsc 升级 UI**（`ui/update/UpdateViewModel.kt` / `UpdateDrawer.kt` / `UpdateFallbackOverlay.kt`）：下载进度抽屉、全部地址不可用时的「官方下载」兜底浮层
- **qsc 安装唤起**：`onDownloadComplete(file)` 后宿主经 FileProvider（authority `${applicationId}.qup.fileprovider`，库已随 Manifest 声明）唤起系统安装器
- **通用场景**：任何自建发布渠道（自有服务器 / GitHub Releases / CDN 多镜像）的 App 升级，服务端只需返回一个 `version.json`

## 快速上手

### 构建 AAR

环境：JDK 21 工具链（qup 必须 JDK21 编译，Gradle 8.13 wrapper 已内置，国内网络默认走阿里云 / 华为云镜像，设 `BrokenDreamCI=true` 切官方源直连）。

```bash
# qup 仓库根目录
./gradlew assembleRelease        # 产物 build/outputs/aar/qup-release.aar
./gradlew test                   # JVM 单测（resolveDownloadUrl 多地址解析 / 故障转移候选）
./gradlew connectedAndroidTest   # 设备测试（SecureConfigStorage 真 Keystore 加密落盘）
```

qsc 侧闭环：`python build_aars.py --lib qup`（自动探测 JDK21 → 打包 → 覆盖 `app/libs/qup-release.aar` → MD5 校验并更新清单）。

### 宿主集成

```kotlin
// app/build.gradle.kts —— AAR 不携带 pom，传递依赖须手动补齐（qsc 中这些版本与 udb 补齐项完全重叠）
dependencies {
    implementation(files("libs/qup-release.aar"))
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.3")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.11.0")
    implementation("androidx.security:security-crypto:1.1.0")
    implementation("androidx.datastore:datastore-preferences:1.1.1")
    implementation("androidx.work:work-runtime-ktx:2.9.1")
    implementation("androidx.core:core-ktx:1.18.0")
}
```

宿主清单需自行声明 `REQUEST_INSTALL_PACKAGES`（库刻意不声明，由宿主决定是否具备安装能力）；`INTERNET` / `ACCESS_NETWORK_STATE` 与 FileProvider 已由库 Manifest 合并带入。

```kotlin
// Application.onCreate()
val config = UpdateConfig(
    serverUrls = listOf("https://example.com/version.json", "https://mirror.example.com/version.json"),
    cdnBaseUrl = "https://cdn.example.com/apk/,https://backup.example.com/apk/", // downloadUrl 为相对文件名时按序拼接
    requireChecksum = true,          // 服务端必须提供合法 fileSha256
    verifyApkIdentity = true,
    verifyApkSignature = true,
)
UpdateGate.isNetworkAllowed = { myNetworkGate.allow() }   // 可选：纯本地模式钩子
UpdateManager.init(this, config).setUpdateListener(object : UpdateListener {
    override fun onNewVersionAvailable(info: VersionInfo) {
        if (resolveUpdateAction(info, config) == UpdateAction.FORCE_DOWNLOAD) startDownload(info)
    }
    override fun onDownloadProgress(progress: Int, bytesDownloaded: Long, totalBytes: Long) { /* 更新进度 UI */ }
    override fun onDownloadComplete(file: File) { installViaFileProvider(file) }  // 安装由宿主完成
    override fun onError(error: UpdateError) { toast(error.userMessage) }
})
VersionCheckWorker.schedulePeriodicCheck(this, config.checkIntervalHours)
```

服务端只需返回 `version.json`：

```json
{
  "versionCode": 10720,
  "versionName": "1.7.20",
  "downloadUrl": "app-1.7.20.apk",
  "changelog": "…",
  "isForceUpdate": false,
  "fileSha256": "64 位十六进制摘要（必填）",
  "fileSize": 59451150,
  "autoUpdate": true
}
```

## 配置

`UpdateConfig` 字段一览（默认值即库内取值）：

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| `serverUrls` | 必填 | 版本检查地址有序列表，第一个为主地址 |
| `checkRetriesPerUrl` | `1` | 单地址瞬时错误的额外重试次数 |
| `checkIntervalHours` | `24` | 后台周期检查间隔（Worker 下限 1 小时） |
| `enableForceUpdate` | `true` | 关闭后服务端 `isForceUpdate=true` 降级为 `NOTIFY` |
| `enableBackgroundCheck` | `true` | WorkManager 后台检查开关 |
| `downloadTimeoutMs` / `connectTimeoutMs` / `readTimeoutMs` | 300000 / 15000 / 30000 | 网络超时 |
| `wifiOnlyDownload` | `true` | 仅 WiFi 自动下载 |
| `allowCleartextDownload` / `allowCleartextCheck` | `false` | 明文 HTTP 放行开关（仅内网联调，且需网络安全配置放行） |
| `requireChecksum` | `true` | 严格摘要模式，缺摘要 / 占位值下载前即拒绝 |
| `verifyApkIdentity` / `verifyApkSignature` | `true` | 包名 + versionCode / 签名校验 |
| `cdnBaseUrl` / `cdnBaseUrlFallback` | 空 | CDN 基地址（逗号分隔多地址按序尝试）与最后一跳兜底 |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsc/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 release 包关不掉三项安全校验？</h4>
    <p><code>requireChecksum / verifyApkIdentity / verifyApkSignature</code> 在 qsc 的 release 与 minifiedDebug 变体编译期硬锁 true——关掉任意一项等于允许安装未经摘要比对 / 包名校验 / 签名校验的 APK。内网联调请改用 debug 变体的 <code>QSC_DEBUG_UPDATE_*</code> 属性，不要动 release。</p>
  </div>
  <div class="faq-item">
    <h4>上线前必须确认什么？</h4>
    <p>服务端 version.json 已填**真实** <code>fileSha256</code>。严格模式是默认行为，缺摘要等于全体用户装不上更新；早期线上 fileMd5 长期是 <code>MD5("")</code> 占位值都无人发现的教训就在这里。</p>
  </div>
  <div class="faq-item">
    <h4>debug 装 release 更新包为什么报签名不一致？</h4>
    <p>debug 与 release 签名不同，<code>verifyApkSignature</code> 按当前运行应用的签名比对下载包，属预期拦截。本地跨签名联调请临时置 false（仅 debug 变体），不要为此放宽线上配置。</p>
  </div>
  <div class="faq-item">
    <h4>下载的 APK 放在哪？</h4>
    <p><code>getExternalFilesDir(null)/qup/downloads/qup_&lt;versionCode&gt;.apk</code>（回退 filesDir）。目录名与 <code>res/xml/qup_file_paths.xml</code> 里 FileProvider 授权路径是**跨文件契约**，改任何一边都会让安装器报「找不到已配置的根路径」；旧包在新下载前自动清理。</p>
  </div>
</div>

<Tip>qup 只负责「检查 → 下载 → 校验」，安装动作由宿主完成；唤起系统安装器需要宿主声明 <code>REQUEST_INSTALL_PACKAGES</code> 并处理「安装未知应用」授权引导。</Tip>

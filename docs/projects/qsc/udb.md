---
layout: DocLayout
sidebar: false
title: '云备份存储库 (udb)'
tagline: '通用 key-value 存储驱动库：GitHub / Gitee 私有仓库、本地缓存、写入队列与后台同步，纯客户端无需服务端'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + OkHttp + WorkManager'
---

## 介绍

云备份存储库仓库为 [cnb.cool/qingshu.work/Android/udb](https://cnb.cool/qingshu.work/Android/udb)，一个可独立构建的 Android Library 模块（namespace `com.qingshu.udb`，当前版本 **1.1.17**，minSdk 24 / compileSdk 36 / JVM 17）。

udb 是「通用存储驱动库」的 Kotlin / Android 实现，与 Rust 版 `udb`、TS 版 unstorage driver 语义一致：同一套 `getItem / setItem / removeItem / hasItem / getKeys` 契约（`StorageDriver` 接口），不同后端通过配置或代码组合切换。**纯客户端模块，无需服务端**——鉴权凭证由用户自己提供，数据落在用户自己的仓库。

在 [青数安全中心](/projects/qsc/) 中，udb 以本地 AAR（`app/libs/udb-release.aar`）形式引入，承担令牌备份到 GitHub / Gitee 私有仓库的存储层：备份文件即仓库中的普通文件，一次写入对应一次 git commit。

## 核心特性

- **六种可插拔驱动**：`memory`（进程内）、`gitee` / `github`（仓库 contents API）、`datastore`（Jetpack DataStore 本地 KV）、`cached`（远端 + 本地缓存包装）、`writequeue`（写入防抖合并队列），全部实现 `StorageDriver`，可互相替换；新增后端只需实现该接口
- **JSON 配置体系**：「信封 + 命名子节点」结构（`{ "driver": "github", "github": { ... } }`），`Udb.fromJson` 一行构造；需要 Context 或组合多驱动的 `datastore` / `cached` / `writequeue` 走 `Udb.fromDriver(...)` 代码构造
- **写入队列**：针对「仓库存储 = 每次写一次 commit」的痛点，`WriteQueueDriver` 在防抖窗口（默认 2 秒）内合并同一 key 的多次写入再批量提交；提交失败的写**保留在队列**等待重试，并通过 `FlushResult(submitted / failed / error)` 如实上报，调用方据此判定是否值得重试
- **后台同步**：`UdbSyncWorker.schedule(context)` 用 WorkManager 在网络可用时执行「先 flush 写队列 → 再 `PULL_MISSING` 只拉不推」两阶段流程，指数退避重试（默认基数 30 秒）；`UdbSync.status: StateFlow<SyncStatus>` 供宿主直接 collect 做「同步中 / 有写未成功」UI
- **双向同步**：`UdbSync.sync(local, remote, strategy)` 让两侧在 key 集合上对齐，四种冲突策略（`MERGE_MISSING` 默认 / `PULL_MISSING` 只拉不推 / `REMOTE_WINS` / `LOCAL_WINS`），受控并发（默认 6），**不做删除传播**——误判「本地没有」为「用户删了」是同步里最不可逆的错误
- **令牌安全**：`TokenStore` 基于 EncryptedSharedPreferences（Android Keystore 派生 AES256-GCM 主密钥）加密保存 PAT / OAuth token；配置类的 `toString()` 刻意脱敏令牌，杜绝日志明文落地
- **GitHub Device Flow 授权**：`GithubAuth` 内置 OAuth Device Flow（`requestDeviceCode` → 用户浏览器输入 userCode → `pollForToken`），不需要 `client_secret`、不需要服务端；Gitee 的 OAuth 换 token 必须带 client_secret，故只走手动 PAT
- **宿主注入口**：`UdbGate.isNetworkAllowed` 联网策略钩子（qsc 用它实现纯本地模式一键断网）；`UdbHttp.install(...)` 覆盖库内 OkHttpClient 的超时与并发；`commitMessage` 生成器可定制写入用户仓库的提交信息

## 使用场景

- **qsc 云备份**（`backup/BackupManager.kt`）：每个已启用的仓库构造驱动链 `CachedDriver(WriteQueueDriver(LoggedDriver(remote)), cache = DataStoreDriver)`——写走队列防抖合并、读优先本地缓存，并把队列与「缓存 ↔ 远端」目标对注册进 `UdbSync`，后台同步覆盖全部仓库
- **qsc 授权流程**（`backup/BackupViewModel.kt`）：GitHub 走 `GithubAuth` Device Flow，令牌经 `TokenStore` 加密落盘；「我的」页的授权状态查询同样读 `TokenStore`（`AppContainer` / `floating/SecurityStatusAggregator`）
- **qsc 纯本地模式**（`ValidatorApp.kt`）：把 `UdbGate.isNetworkAllowed` 指向宿主的网络闸门，闸门关闭时库内每次请求前即被拦下，不发请求
- **通用场景**：任何需要「把配置 / 小文件同步到用户自己的 Git 仓库」的 App 均可复用，换 GitLab / 自建 Gitea 只需基于 `ContentsClient` 新增驱动

## 快速上手

### 构建 AAR

环境：JDK 21 工具链（udb 必须 JDK21 编译，Gradle 8.13 wrapper 已内置，国内网络默认走阿里云 / 华为云镜像，设 `BrokenDreamCI` 环境变量切官方源直连）。

```bash
# udb 仓库根目录
./gradlew assembleRelease        # 产物 build/outputs/aar/udb-release.aar
./gradlew test                   # JVM 单测（WriteQueueDriver 取消安全 / PathUtil 键名白名单 / UdbError.retryable）
./gradlew connectedAndroidTest   # 设备测试（TokenStore 走真 Keystore，JVM 无法覆盖）
```

qsc 侧统一用根目录 `build_aars.py` 闭环构建：自动探测 JDK21 → 打包 → 复制到 `app/libs/udb-release.aar` → 逐字节 MD5 校验并更新 `MD5SUMS.md5` 清单：

```bash
python build_aars.py --lib udb    # 只打 udb
python build_aars.py --check      # 仅校验现有 AAR 与清单一致
```

### 宿主集成

```kotlin
// app/build.gradle.kts —— AAR 不携带 pom 传递依赖，以下外部依赖必须手动补齐（版本对齐 udb 编译版）
dependencies {
    implementation(files("libs/udb-release.aar"))
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.11.0")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.3")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("androidx.security:security-crypto:1.1.0")
    implementation("androidx.datastore:datastore-preferences:1.1.1")
    implementation("androidx.work:work-runtime-ktx:2.9.1")
}
```

清单需声明 `INTERNET` 权限（库 Manifest 已自带，宿主合并即得）。典型用法（qsc 同款驱动链）：

```kotlin
import com.qingshu.udb.Udb
import com.qingshu.udb.auth.TokenStore
import com.qingshu.udb.config.GithubOptions
import com.qingshu.udb.drivers.*
import com.qingshu.udb.sync.*

// 1) 令牌：从加密存储读取（GitHub 走 Device Flow 授权后写入，见 GithubAuth）
val token = TokenStore(context).getToken("github") ?: return promptLogin()

// 2) 驱动组合：远端仓库 + 写入队列 + 本地缓存
val remote = GithubDriver(GithubOptions(repo = "owner/repo", token = token))
val queue = WriteQueueDriver(remote = remote, debounceMillis = 2_000)
val cache = DataStoreDriver.create(context, name = "udb_backup")
val db = Udb.fromDriver(CachedDriver(remote = queue, cache = cache, ttlMillis = null))

// 3) 注册并调度后台同步
UdbSync.register(queue)
UdbSyncWorker.schedule(context)

// 4) CRUD 全部是挂起函数
db.setItem("backup-2026-09-27.qsc", encryptedBlob)
val keys = db.getKeys()
```

## 配置

### UdbConfig JSON

```json
{
  "driver": "github",
  "github": { "repo": "owner/repo", "branch": "main", "dir": "/kv", "token": "xxx" }
}
```

| 字段 | 适用驱动 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `driver` | 全部 | 必填 | `memory` \| `gitee` \| `github` |
| `repo` | gitee / github | 必填 | `owner/repo` |
| `branch` | gitee / github | `master` / `main` | 目标分支 |
| `dir` | gitee / github | `/` | 存储根目录 |
| `token` | gitee / github | 必填 | 用户 PAT / OAuth token（勿序列化进配置文件） |
| `apiURL` | gitee / github | 官方公开 API | contents API 基地址，自建实例可覆盖 |
| `ttl` | gitee / github | `600` | 保留字段 |
| `initial` | memory | `{}` | 预置数据 |

### 宿主注入口

| 注入口 | 作用 | 默认行为 |
| --- | --- | --- |
| `UdbGate.isNetworkAllowed` | 联网策略钩子，每次请求前查询 | `null` 一律放行 |
| `UdbHttp.install(client)` | 覆盖共享 OkHttpClient | 连接 / 读 30s、调用 60s、单主机并发 8 |
| `Udb.fromConfig(commitMessage = ...)` | 定制提交信息（会永久进入用户仓库历史） | 库内默认模板 |
| `UdbSyncWorker.schedule(backoffSeconds, workName)` | 退避基数与 unique work 名 | 30s / `udb-sync` |

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsc/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么它不是低延迟 KV？</h4>
    <p>Gitee / GitHub 驱动每次写入是一次 git commit：延迟高且污染提交历史。生产用法必须叠加 <code>WriteQueueDriver</code>（写合并）+ <code>CachedDriver</code>（读加速），qsc 的备份链路即如此组合。</p>
  </div>
  <div class="faq-item">
    <h4>getKeys 为什么「失败必须抛、不得吞成空列表」？</h4>
    <p>空列表对调用方只意味着「这里什么都没有」。列目录失败（凭据失效 / 限流）与「一个 key 都没有」是完全不同的事——<code>UdbSync.sync</code> 拿两侧 key 集合决定推拉方向，把前者当成后者会把本地全量推送上去。同理，键名经 <code>PathUtil</code> 白名单校验，含 <code>/</code>、<code>..</code> 等一律抛 <code>InvalidKey</code>，防止越目录访问。</p>
  </div>
  <div class="faq-item">
    <h4>写入队列会丢数据吗？</h4>
    <p>队列为内存态：进程被杀时未提交的写会丢失。要求强一致的宿主需自行持久化 pending 值（如复用 DataStoreDriver）并在启动时恢复后 flush。</p>
  </div>
  <div class="faq-item">
    <h4>并发写同一个文件会怎样？</h4>
    <p>contents API 带 <code>sha</code> 乐观锁，并发写会因 sha 过期返回 409，需在应用层重试。另外 GitHub contents API 对 &gt;1MB 文件返回空内容，本库会得到 <code>null</code>；<code>getKeys</code> 只列当前 <code>dir</code> 一层，key 请限制为单层文件名。</p>
  </div>
  <div class="faq-item">
    <h4>换设备 / 重装要重新授权吗？</h4>
    <p>要。令牌只加密存在本机 Keystore 下，不随备份走；这是「无服务端」架构的代价，换来的是凭证永不经过第三方。</p>
  </div>
</div>

<Warning>令牌即仓库钥匙：PAT / OAuth token 必须经 TokenStore 加密存储，严禁明文落盘或进日志；GitHub OAuth App 不要使用 client_secret（Device Flow 不需要），避免凭证进包体。</Warning>

---
layout: DocLayout
sidebar: false
title: 'udb 云备份存储库'
tagline: '六种可插拔驱动、JSON 配置、写入队列与双向同步'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Android Library + WorkManager'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

独立 Android Library 模块（namespace `com.qingshu.udb`，版本 1.1.18，minSdk 24 / compileSdk 36 / JVM 17），纯客户端模块、无需服务端。在 qsc 中以本地 AAR（`app/libs/udb-release.aar`）引入，承担令牌备份到 GitHub / Gitee 私有仓库的存储层。

本篇是 qsc 参考手册中的库集成篇，只讲 udb 对外 API、配置与同步边界；宿主侧的网络闸门与整体协作见[架构与模块](/projects/qsc/dev/01-architecture.html)。

## 核心特性

- **六种可插拔驱动**：`memory` / `gitee` / `github` / `datastore` / `cached` / `writequeue`，全部实现 `StorageDriver`（getItem / setItem / removeItem / hasItem / getKeys），可互相替换
- **JSON 配置体系**：「信封 + 命名子节点」结构（`{ "driver": "github", "github": { ... } }`），`Udb.fromJson` 一行构造；需要 Context 或组合多驱动的走 `Udb.fromDriver(...)`
- **写入队列**：`WriteQueueDriver` 在防抖窗口（默认 2 秒）内合并同一 key 的多次写入再批量提交；失败的写保留在队列等待重试，通过 `FlushResult(submitted / failed / error)` 如实上报
- **后台同步**：`UdbSyncWorker.schedule(context)` 用 WorkManager 执行「先 flush 写队列 → 再 `PULL_MISSING` 只拉不推」两阶段流程，指数退避重试
- **双向同步**：四种冲突策略（`MERGE_MISSING` 默认 / `PULL_MISSING` / `REMOTE_WINS` / `LOCAL_WINS`），受控并发（默认 6），**不做删除传播**
- **令牌安全**：`TokenStore` 基于自管 AndroidKeyStore + AES/GCM（2026-12 从 EncryptedSharedPreferences 迁移，去掉 security-crypto）加密保存 PAT / OAuth token；配置类 `toString()` 刻意脱敏
- **GitHub Device Flow**：内置 OAuth Device Flow，不需 client_secret、不需服务端；Gitee 只走手动 PAT
- **宿主注入口**：`UdbGate.isNetworkAllowed` 联网策略钩子（qsc 纯本地模式）

## 使用场景

qsc 云备份构造驱动链 `CachedDriver(WriteQueueDriver(LoggedDriver(remote)), cache = DataStoreDriver)`——写走队列防抖合并、读优先本地缓存；授权走 `GithubAuth` Device Flow；纯本地模式把 `UdbGate.isNetworkAllowed` 指向宿主网络闸门。

## 驱动链的组合与数据流

qsc 实际用的不是单一驱动，而是四层组合，每层的职责不可互换：

```text
写入：CachedDriver(WriteQueueDriver(LoggedDriver(remote)), cache=DataStoreDriver)
   │
   ├─ WriteQueueDriver：2s 防抖窗口内合并同一 key 的多次写
   │     └─ 失败写保留队列，等重试；FlushResult(submitted/failed/error) 如实上报
   ├─ LoggedDriver：记录操作日志（脱敏）
   └─ remote：github / gitee 私有仓库 contents API
   │
读取：先查 DataStore 本地缓存 → 命中直接返回 → 未命中走远端并回填缓存

后台同步 UdbSyncWorker.schedule(context)（WorkManager，指数退避）：
   阶段 1：flush 写队列（把待写全部提交）
   阶段 2：PULL_MISSING（只拉远端有、本地无的，不推本地覆盖远端）
```

组合顺序的意义：写队列必须在 remote 外层才能合并；缓存必须在最外层才能挡住读请求——顺序反了会出现"写进缓存但没落远端"或"每次读都打网络"。

## 冲突策略的决策表

四种 `ConflictPolicy` 决定同步时谁赢：

| 策略 | 行为 | 适用 |
| --- | --- | --- |
| `MERGE_MISSING`（默认） | 只补缺失项，双方都有冲突时保留本地 | 多设备使用，安全性优先 |
| `PULL_MISSING` | 只拉远端有、本地无的，**不推**本地 | 后台同步阶段 2 |
| `REMOTE_WINS` | 远端覆盖本地 | 明确以云端为准 |
| `LOCAL_WINS` | 本地覆盖远端 | 明确以本机为准 |

**不做删除传播**是刻意设计：把"本地没有"误判为"用户删了"是同步里最不可逆的错误。所以在 A 设备删除的条目不会在 B 设备消失——要真删得在每台设备上分别操作。

## 令牌安全的三层

| 层 | 机制 | 防什么 |
| --- | --- | --- |
| 存储 | EncryptedSharedPreferences，主密钥由 Android Keystore 派生 AES256-GCM | 明文 token 落盘被读 |
| 传输 | GitHub Device Flow（不需 client_secret、不需服务端）；Gitee 手动 PAT | 凭证不经过自建服务 |
| 显示 | 配置类 `toString()` 刻意脱敏 | 日志/崩溃报告泄露 token |

备份密码是**唯一解密钥匙**，忘记无法找回——Gitee 因 OAuth 换 token 必须带 client_secret 所以只走手动 PAT，GitHub 则可用 Device Flow 免密授权。

## 宿主网络闸门的接入

`UdbGate.isNetworkAllowed` 是宿主注入的策略钩子。qsc 纯本地模式下把它指向 `NetworkGate`，闸门关闭时库内**每次请求前**被拦下——不是只在同步入口判断。这样切到纯本地模式后，即使 WorkManager 里残留同步任务也不会漏网。

## 注意事项

::: tip 不做删除传播
误判「本地没有」为「用户删了」是同步里最不可逆的错误，udb 刻意不做删除传播。
:::

::: warning 令牌即凭证
备份密码是唯一解密钥匙，忘记无法找回。Github Device Flow 不需要 client_secret，Gitee 因 OAuth 换 token 必须带 client_secret 故只走手动 PAT。
:::
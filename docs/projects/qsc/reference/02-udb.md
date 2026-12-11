---
layout: DocLayout
sidebar: false
title: 'udb 云备份存储库'
tagline: '六种可插拔驱动、JSON 配置、写入队列与双向同步'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Android Library + WorkManager'
---

[← 返回 qsc](/projects/qsc/)

独立 Android Library 模块（namespace `com.qingshu.udb`，版本 1.1.17，minSdk 24 / compileSdk 36 / JVM 17），纯客户端模块、无需服务端。在 qsc 中以本地 AAR（`app/libs/udb-release.aar`）引入，承担令牌备份到 GitHub / Gitee 私有仓库的存储层。

## 核心特性

- **六种可插拔驱动**：`memory` / `gitee` / `github` / `datastore` / `cached` / `writequeue`，全部实现 `StorageDriver`（getItem / setItem / removeItem / hasItem / getKeys），可互相替换
- **JSON 配置体系**：「信封 + 命名子节点」结构（`{ "driver": "github", "github": { ... } }`），`Udb.fromJson` 一行构造；需要 Context 或组合多驱动的走 `Udb.fromDriver(...)`
- **写入队列**：`WriteQueueDriver` 在防抖窗口（默认 2 秒）内合并同一 key 的多次写入再批量提交；失败的写保留在队列等待重试，通过 `FlushResult(submitted / failed / error)` 如实上报
- **后台同步**：`UdbSyncWorker.schedule(context)` 用 WorkManager 执行「先 flush 写队列 → 再 `PULL_MISSING` 只拉不推」两阶段流程，指数退避重试
- **双向同步**：四种冲突策略（`MERGE_MISSING` 默认 / `PULL_MISSING` / `REMOTE_WINS` / `LOCAL_WINS`），受控并发（默认 6），**不做删除传播**
- **令牌安全**：`TokenStore` 基于 EncryptedSharedPreferences（Keystore 派生 AES256-GCM 主密钥）加密保存 PAT / OAuth token；配置类 `toString()` 刻意脱敏
- **GitHub Device Flow**：内置 OAuth Device Flow，不需 client_secret、不需服务端；Gitee 只走手动 PAT
- **宿主注入口**：`UdbGate.isNetworkAllowed` 联网策略钩子（qsc 纯本地模式）

## 使用场景

qsc 云备份构造驱动链 `CachedDriver(WriteQueueDriver(LoggedDriver(remote)), cache = DataStoreDriver)`——写走队列防抖合并、读优先本地缓存；授权走 `GithubAuth` Device Flow；纯本地模式把 `UdbGate.isNetworkAllowed` 指向宿主网络闸门。

## 注意事项

::: tip 不做删除传播
误判「本地没有」为「用户删了」是同步里最不可逆的错误，udb 刻意不做删除传播。
:::

::: warning 令牌即凭证
备份密码是唯一解密钥匙，忘记无法找回。Github Device Flow 不需要 client_secret，Gitee 因 OAuth 换 token 必须带 client_secret 故只走手动 PAT。
:::
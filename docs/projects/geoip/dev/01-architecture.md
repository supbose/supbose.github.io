---
layout: DocLayout
sidebar: false
title: '架构与请求链路'
tagline: '目录职责、模块调用关系、按需加载链路与请求处理时序'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Functions / esbuild / Netlify Blobs / 原生 JS ESM'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 的架构可以概括为「一个函数 + 五个解析器 + 三层存储 + 一个静态页」。函数是唯一入口，解析器全是自研只读实现，存储层把 Blobs 或本地目录统一成随机访问字节源，静态页与函数同源发布。构建时 esbuild 把入口及其 import 图（整个 `src/`）打包进函数，库文件不入包、走 Blobs，绕开了 Lambda 的体积上限。

理解架构的关键是两条链路：一是**加载链路**（函数实例如何按需从 store 取库、解析、常驻内存），二是**请求链路**（一次查询如何分派参数、选库、合并结果、写缓存头）。本页逐层展开，解析器内部实现见[解析器实现](/projects/geoip/dev/02-parsers.html)，存储配置见[配置项](/projects/geoip/reference/02-configuration.html)。

## 核心特性

- **单一函数入口** — `netlify/functions/geoip.mjs` 导出 handler 与 `config.path`，`healthz` 是函数内分支
- **esbuild 内联 src** — 入口 import 的 `src/*.js` 被打包进函数，运行时无模块解析成本
- **模块级缓存** — `readers`、`loading`、`ready`、`loadStats`、`storePromise` 都是模块级变量，实例内复用
- **按需加载 + 并发去重** — `ensure(key)` 用 `loading: Map` 保证同一库并发只加载一次，失败后清 Promise 以便重试
- **GeoLookup 实例复用** — 构造函数是解构赋值（值拷贝），后加载的库通过 `Object.assign(ready, readers)` 同步进已创建的实例
- **三层存储适配** — `openStore()` 在本地目录 / deploy store / 站点级 store 间选择，`fallbackStore` 提供主备回退

## 目录与职责

| 路径 | 职责 |
| --- | --- |
| `netlify/functions/geoip.mjs` | 函数入口：路由分派、参数归一、按需加载、缓存头、错误响应；导出 `config.path` |
| `src/store.mjs` | 存储适配：`localFileStore`（目录）、`fallbackStore`（主备）、`openStore`（三层选择） |
| `src/memory-source.js` | `MemorySource`：把整份 Buffer 包装成 `size`/`read`/`readRange` 随机访问源 |
| `src/mmdb.js` | MaxMind DB 只读异步解析器（`Mmdb.open` / `lookup(bytes)`） |
| `src/ipdb.js` | 纯真 ipdb 只读异步解析器（`IpdbReader.open` / `lookup(ip)`），按字段名取值 |
| `src/ip2region.js` | ip2region xdb 只读解析器（`XdbReader.open` / `lookup(ip)`），v4/v6 |
| `src/ipaddr.js` | IP 字符串解析（`parseIp`）：IPv4/IPv6、端口、映射地址归一 |
| `src/lookup.js` | 多库合并：`GeoLookup`、`normalizeDb`、`normalizeLang`、`LookupError`、字段优先级与翻译 |
| `src/zh-en-map.js` | 中英地名/运营商映射表与 `normalizeRegion` / `translateRegion` / `translateIsp` |
| `public/index.html` | 单文件查询页：静态站发布目录 `public/` 的唯一页面 |
| `public/LICENSE.md` | 随站点发布的授权说明（`/LICENSE.md`） |
| `netlify.toml` | 构建命令、函数目录、发布目录、esbuild、ignore 规则 |
| `scripts/stage-blobs.mjs` | 构建期：`data/` → `.netlify/blobs/deploy/geoip/` |
| `scripts/inject-version.mjs` | 构建期：把 `package.json.version` 注入页脚 |
| `scripts/upload-site-blobs.mjs` | 本地 CLI 路线：上传五库到站点级 store |
| `scripts/deploy-local.mjs` | 本地 CLI 部署入口：`GEOIP_SKIP_DEPLOY_STORE=1` + `netlify deploy --prod` |
| `scripts/update-databases.mjs` | 每周更新：拉取上游、sha256 比对、原子覆盖 |
| `test/verify.js` | 全量自检：模拟 Blobs、直接调函数处理器 |
| `bench/load.js` | 冷启动基准：首次加载耗时、内存增量、500 次热查询 |
| `data/` | 五库（约 144MB）+ `LICENSE.md`；`Country-without-asn.mmdb` 仅留档 |
| `.github/workflows/deploy.yml` | 每周定时更新数据库的 GitHub Actions |
| `.cnb.yml` | CNB → GitHub 同步（钩子复用：tag / 手动按钮） |

## 模块调用关系

```text
netlify/functions/geoip.mjs
  ├─ import → src/mmdb.js        (Mmdb)
  ├─ import → src/ipdb.js        (IpdbReader)
  ├─ import → src/ip2region.js   (XdbReader)
  ├─ import → src/memory-source.js (MemorySource)
  ├─ import → src/lookup.js      (GeoLookup, LookupError, normalizeDb/Lang)
  ├─ import → src/ipaddr.js      (parseIp)
  └─ import → src/store.mjs      (openStore → @netlify/blobs)
                                      │
src/lookup.js ──import──▶ src/ipaddr.js (parseIp)
              ──import──▶ src/zh-en-map.js (translateRegion/Isp, 映射表)
```

`src/store.mjs` 静态导入 `@netlify/blobs`（`getDeployStore` / `getStore`），注释明确说明：动态 import 会被 esbuild 漏掉，静态才能打进 bundle。`src/lookup.js` 自身也 `parseIp`，用于 `raw()` / `lookup()` 校验输入。

## 加载链路

函数实例首次处理请求时按需加载库，链路如下：

```text
ensure(key)                         # netlify/functions/geoip.mjs
  ├─ readers[key] 已有 → 直接返回（常驻内存，亚毫秒）
  ├─ loading.has(key) → 返回进行中的 Promise（并发去重）
  └─ 否则新建 task：
       getStore() → openStore(BLOB_STORE)
         ├─ GEOIP_LOCAL_DIR 设置 → localFileStore(dir)
         ├─ deploy store + site store 都在 → fallbackStore(deploy, site)
         └─ 只有一个 → 用它；都没有 → throw
       loadOne(store, prefix, FILES[key])
         ├─ store.getMetadata(name) → 无则 return null（库不存在）
         └─ store.get(name, {type:'arrayBuffer'}) → Buffer + etag
       按 key 构造 reader：
         city/asn → Mmdb.open(MemorySource(...))
         qqwry    → IpdbReader.open(MemorySource(...))
         ip2regionV4/V6 → XdbReader.open(buffer)
       readers[key] = reader
       loadStats.ms += 耗时；bytes += 库大小；versions[key] = etag
       finally: loading.delete(key)   # 失败清 Promise，下次重试
```

`getLookup(keys)` 用 `Promise.all(keys.map(ensure))` 并行加载所需库，然后把最新 `readers` 用 `Object.assign` 同步进复用的 `GeoLookup` 实例（`ready`）。`keysFor(db, lang)` 决定本次需要的 key：

| db | lang | keys |
| --- | --- | --- |
| `qqwry` | zh | `qqwry` |
| `qqwry` | en | `qqwry` + `city`（补查英文名） |
| `ip2region` | 任意 | `ip2regionV4` + `ip2regionV6` |
| `mmdb` | 任意 | `city` + `asn` |
| `all` | 任意 | 全部五库 |

`healthz` 调用 `getLookup(ALL_KEYS)` 显式加载全部五库，报告节点数/段数。

## 请求处理时序

一次 `GET /api/geoip/1.2.3.4?lang=en&db=qqwry` 的执行顺序：

```text
1. OPTIONS → 204；非 GET/HEAD → 405
2. 解析 URL，取路径段与 query，判断 tail === 'healthz'
3. explicit = ?ip= 或路径段；input = explicit || clientIp(req, context)
4. 无 input → 400（无 errorCode）
5. lang = normalizeLang(?lang) → 非法 400 INVALID_LANG
6. db = 显式归一化 ?? (lang==='en' ? 'all' : 'qqwry') → 非法 400 INVALID_DB
7. type = 归一(?type) → 非法 400 INVALID_TYPE
8. parseIp(input)；若 wantVersion 且族不符：
     显式 IP → 400 IP_VERSION_MISMATCH；访问者 → 404 IP_VERSION_NOT_FOUND
9. getLookup(keysFor(db, lang)) → 按需加载所需库
10. lookup.lookup(input, {db, lang}) → 合并查询与翻译
     ├─ parseIp 失败 → LookupError(INVALID_IP)
     ├─ 三源都无国家信息 → LookupError(NOT_FOUND)
     └─ 返回 data（含 sources、geoCenter）
11. 写缓存头：explicit → CDN 1天 + 浏览器 1小时；否则 private, no-store
12. 返回 {code:200, data}
     LookupError → 400/404 + errorCode + ip；其他异常 → 500
```

## 请求链路的两端

**访客 IP 还原**（`clientIp()`）：经 Cloudflare 代理时 Netlify 看到的是 CF 边缘节点 IP（会被判成美国），函数仅当请求带 `cf-ray` 且 host 不以 `.netlify.app` 结尾时采用 `cf-connecting-ip`；否则依次取 `x-nf-client-connection-ip`、`x-forwarded-for` 首段、`context.geo.ip`。

**静态页**：`public/index.html` 独立运行，首屏 `GET /api/geoip`，把真实请求与响应渲染到右侧面板；它不参与函数链路，只是接口的消费者。

## 使用场景

| 场景 | 涉及的模块 | 关键点 |
| --- | --- | --- |
| 默认中文查询 | 函数 → ensure(qqwry) → IpdbReader → lookup | 只载一库，冷启动最省 |
| 英文全信息 | 函数 → ensure(all 五库) → Mmdb + Ipdb + Xdb → lookup + zh-en-map | 坐标取 City、运营商经映射表翻译 |
| 健康检查 | 函数 → getLookup(ALL_KEYS) → healthz 分支 | 全量加载，报告节点/段数 |
| 本地自检 | test/verify.js → GEOIP_LOCAL_DIR → localFileStore | 不访问 Blobs，模拟全库/纯库/ip2region-only |
| 构建发布 | inject-version → stage-blobs → esbuild 打包 → Netlify 上传 Blobs | 库不入包 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 后加载的库对已建实例不可见 | `getLookup()` 是否 `Object.assign(ready, readers)` | `GeoLookup` 构造是值拷贝，不同步则 `ready` 仍持旧引用 |
| 同一库被并发加载多次 | `loading: Map` 是否生效 | `ensure` 用 Map 存 Promise，失败后 finally 清理以便重试 |
| 函数包体积超限 | 是否把 `data/` 打进包 | 库走 Blobs，`node_bundler = esbuild`；勿用 `included_files` |
| 模块找不到 | `@netlify/blobs` 是否动态 import | 必须静态 import，esbuild 才能打包 |

<div class="faq">
  <div class="faq-item">
    <h4>readers 是模块级变量，多请求串台吗？</h4>
    <p>Netlify 函数实例在同一容器内复用，模块级缓存是有意为之：<code>readers</code> 存已解析的库、<code>ready</code> 复用查询器，所有请求共享只读库、<code>lookup()</code> 无可变状态。不同实例各自独立。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要 Object.assign(ready, readers)？</h4>
    <p><code>GeoLookup</code> 构造函数用解构赋值（值拷贝），已创建的 <code>ready</code> 不会自动看到后来加载的库；<code>getLookup()</code> 每次把最新 readers 拷进 ready，保证按需加载的库对复用实例可见。</p>
  </div>
  <div class="faq-item">
    <h4>MemorySource 为什么只实现 read/readRange？</h4>
    <p>Netlify Blobs 不支持 Range，必须整份取回；三个解析器通过统一的异步 <code>read</code>/<code>readRange</code> 接口访问字节，<code>close()</code> 为空实现（内存无需关闭）。</p>
  </div>
</div>

更多见[解析器实现](/projects/geoip/dev/02-parsers.html)、[测试与基准](/projects/geoip/dev/03-testing-and-bench.html)与[故障排查](/projects/geoip/dev/04-troubleshooting.html)。

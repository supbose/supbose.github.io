---
layout: DocLayout
sidebar: false
title: '测试与基准'
tagline: 'test/verify.js 全量自检、bench/load.js 冷启动基准与覆盖率清单'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Node.js / test/verify.js / bench/load.js'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 没有引入测试框架，自检与基准都是纯 Node.js 脚本：`test/verify.js` 用本地目录模拟 Blobs、直接调用 Netlify 函数处理器，覆盖 44 项断言；`bench/load.js` 测首次加载耗时、内存增量与 500 次热查询平均耗时。两者都通过 `GEOIP_LOCAL_DIR` 把库指向本地目录，不访问 Blobs，因此可在开发机上离线运行。

自检脚本的核心是 `check(name, fn)` 包装器：每项独立 try/catch，失败只记数不中断，最后打印「通过 N，失败 M」，有失败则退出码 1。它用 `mkdtempSync` + `symlinkSync` 准备三种库布局（全量 / 纯真-only / ip2region-only），通过给 import URL 加查询串（`?qqwry-only=<ts>`）加载多份独立函数实例，分别验证缺库时的行为。

## 核心特性

- **零测试框架** — 纯 Node.js 断言（`expect`）+ 自写 `check` 包装，结果逐项打印
- **模拟 Blobs** — `GEOIP_LOCAL_DIR` 指本地目录，`localFileStore` 提供与 Blob store 相同的 `get` / `getMetadata` 接口
- **三种库布局** — full（五库）、qqwry-only、ip2region-only，验证缺库时的 NOT_FOUND 行为
- **真实函数调用** — 直接 `import` 函数处理器，用 `new Request(url, init)` 构造请求，不经网络
- **冷启动基准** — 测首次请求（加载+查询）耗时、RSS/堆增量、500 次热查询平均耗时
- **symlink 复用** — 临时目录用符号链接指向真实库，避免复制 144MB

## 使用场景

- **发版前自检**：本地跑 `npm run verify`，确认全部断言通过
- **换库验证**：用生产库全量自检，确认新库能被三个解析器正确读取
- **性能回归**：改解析器或加载逻辑后跑 `npm run bench`，对比首载耗时与内存增量
- **缺库场景验证**：qqwry-only / ip2region-only 模式验证函数在部分库缺失时的行为

## 快速上手

### 准备库

自检需要 qqwry 库（必需），City/ASN 可用 MaxMind test-data 或仓库里的生产库。两种运行方式：

```bash
# 方式一：用 MaxMind test-data（干净的标准测试数据）
GEOIP_TESTDATA=<MaxMind test-data 目录> GEOIP_SOURCE_DIR=data node test/verify.js

# 方式二：用仓库里的生产库跑全量（本机即此方式）
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb node test/verify.js
```

缺 qqwry 会在启动阶段退出码 2；其他库缺失则对应断言会失败但不中断整套测试。

### 运行自检

```bash
npm run verify
```

期望输出（逐项 ok，末尾通过 44、失败 0）：

```text
  ok    healthz：报告已加载的库（含 ip2region 段数）
  ok    默认数据源是纯真：db=qqwry 且无 geoCenter
  ...
通过 44，失败 0
```

### 运行基准

```bash
GEOIP_LOCAL_DIR=data npm run bench
```

输出包含：

```text
库文件：
  GeoLite2-City.mmdb: xxx.x MB
  ...
  合计: xxx.x MB

首次请求（加载 + 查询）：xxxx ms
  首条结果: {"code":200,"data":{...}}
RSS 增量：xxx.x MB（rss xxx → xxx）
堆增量：xxx.x MB

热查询 500 次：xxx ms，平均 x.xx ms/次
```

基准脚本 runs：先起函数并做一次请求（触发按需加载），记录耗时与 `process.memoryUsage()` 前后差；再跑 500 次热查询测平均。最后清理临时目录。

## 自检覆盖清单

### 基础与路由

| 覆盖点 | 断言 |
| --- | --- |
| healthz | `ok:true`、city/qqwry 节点数 >0、ip2region v4/v6 段数 >0 |
| 默认数据源 | `db=qqwry`、GB 国家码、EU 大洲、无 geoCenter |
| query 查询 | `?ip=` 命中、`countryCode=CN`、`city=杭州` |
| 访问者 IP | 不传 IP 用 ctx.geo.ip、响应 `private, no-store`、无 CDN 头 |
| 方法 | OPTIONS → 204、POST → 405 |
| db 别名 | `source=ip2region` 生效 |

### 数据源与字段

| 覆盖点 | 断言 |
| --- | --- |
| `db=mmdb` | 坐标格式 `^-?\d+\.\d{6}$` |
| `db=ip2region` | 省市写法、无 geoCenter |
| `db=all` | qqwry 优先合并、浙江/杭州 |
| districts | 8.8.8.8 → 山景城、iana=美国 |
| NOT_FOUND | 203.0.113.9 → 404 |
| INVALID_IP | 999.0.0.1 → 400 |
| IPv4 国内 | 114.114.114.114 → 江苏/南京 |
| IPv6 | 2400:3200::1 → CN；db=ip2region 2001:4860:4860::8888 → US |

### 语言与翻译

| 覆盖点 | 断言 |
| --- | --- |
| `lang=en`（mmdb） | 大洲 Europe、国家无中文、`sources.country=mmdb` |
| `lang=zh` 等价 | 传与不传结果一致 |
| 大写归一 | `EN` 等价于 `en` |
| lang=en 补查 City | 默认 db=qqwry 时查询不破坏 |
| 英文默认库 | `en` → `all`、`zh` → `qqwry`、all 带坐标 |
| 显式 db 不被覆盖 | qqwry/mmdb/ip2region 显式值保持 |
| 国内地名拼音 | 四川/成都 → Sichuan/Chengdu、中国电信 → China Telecom |
| 国外地名翻译 | 8.8.8.8 → California/Santa Clara/Mountain View/Google Public DNS |
| 国外 ISP | OpenDNS、Cloudflare 无中文残留 |
| 行政后缀归一 | 自治州等带后缀地名能翻译 |
| mmdb 缺国家时翻译 | 1.1.1.1 → Australia、`qqwry+map` |
| +map 来源标注 | province/city/isp 标 `qqwry+map`、country 标 `mmdb` |
| 未收录保留中文 | 纯函数 `translateRegion('银河系中心市')` 返回空 |
| INVALID_LANG | `lang=fr` → 400 |

### 参数校验与缺库

| 覆盖点 | 断言 |
| --- | --- |
| `type=ip4` 查自己 | 200 |
| `type=ip6` 查自己（IPv4 连接） | 404 IP_VERSION_NOT_FOUND |
| `type=ip6` 查 IPv4 地址 | 400 IP_VERSION_MISMATCH |
| `type=ip4` 查 IPv6 地址 | 400 IP_VERSION_MISMATCH |
| INVALID_TYPE | `type=ip9` → 400 |
| INVALID_DB | `db=foobar` → 400 |
| CORS 与缓存头 | `Access-Control-Allow-Origin: *`、CDN 头含 max-age、content-type 含 charset |
| qqwry-only | 国内 IP 有省市与非空运营商；db=mmdb 无库 → 404 |
| ip2region-only | 默认 db=qqwry → 404；db=ip2region IPv4/IPv6 命中、无数据 → 404 |

## 配置

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `GEOIP_TESTDATA` | `<test>/data` | MaxMind test-data 目录 |
| `GEOIP_SOURCE_DIR` | `GEOIP_TESTDATA` | 真实库目录 |
| `QQWRY_IPDB` | `<sourceDir>/qqwry.ipdb` | 指定纯真库 |
| `GEOIP_CITY` / `GEOIP_ASN` | test-data 下对应文件 | 指定 City / ASN 库 |
| `GEOIP_IP2R_V4` / `GEOIP_IP2R_V6` | `<sourceDir>/ip2region_v{4,6}.xdb` | 指定 xdb |
| `GEOIP_LOCAL_DIR` | 脚本内自动设置（verify）/ 必填（bench） | 本地目录适配器 |

`bench/load.js` 的 `GEOIP_LOCAL_DIR` 必须显式设置，否则退出码 2；路径会被 `path.resolve` 转成绝对路径再 symlink（临时目录在 `/tmp`，相对路径会解析失败）。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| verify 退出码 2 | `qqwry.ipdb` 是否存在 | 必需库缺失，脚本启动阶段就退出 |
| 部分断言 FAIL | 库的组合是否正确 | 缺 City/ASN/xdb 会让对应断言失败；用生产库全量方式重跑 |
| bench 退出码 2 | 是否设了 `GEOIP_LOCAL_DIR` | 基准脚本不提供默认值 |
| 基准耗时远高于线上预期 | 是否在本地用全量库 | 本地从磁盘 symlink 读、无网络下载，只能作为解析与内存下限参考；线上冷启动还含 Blobs 下载 |

<div class="faq">
  <div class="faq-item">
    <h4>自检为什么能测多份函数实例？</h4>
    <p>用动态 import 加不同查询串（<code>?qqwry-only=&lt;ts&gt;</code>）让 ESM 把它们当不同模块加载，各自有独立的模块级缓存，再切换 <code>GEOIP_LOCAL_DIR</code> 指向不同库目录，就能模拟缺库场景。</p>
  </div>
  <div class="faq-item">
    <h4>基准里的「热查询 500 次」说明什么？</h4>
    <p>库已常驻实例内存后，单次查询的平均耗时。它反映解析与合并的纯计算成本；线上首次请求还含从 Blobs 下载库的耗时，需另看「首次请求」指标。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要按需加载而不预载全部？</h4>
    <p>五库约 144MB，默认中文查询只需 qqwry（约 40MB）。按需加载让冷启动下载量省约 72%（1.0.13 优化）；<code>loadStats.bytes</code> 反映实际加载量。</p>
  </div>
</div>

更多见[架构与请求链路](/projects/geoip/dev/01-architecture.html)与[故障排查](/projects/geoip/dev/04-troubleshooting.html)。

---
layout: DocLayout
sidebar: false
title: '限制与错误'
tagline: '错误码全表、地址族校验、库大小与解码上限、已知限制与安全边界'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Functions / 解析器边界 / cz88 对齐错误结构'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

本页收拢 geoip 的「硬边界」：哪些输入会被拒、解析器对库文件有哪些硬性校验、函数运行环境有哪些限制，以及哪些数据项目**刻意不输出**。这些规则散落在 `netlify/functions/geoip.mjs`（参数校验）、`src/mmdb.js` / `src/ipdb.js` / `src/ip2region.js`（格式校验与解码上限）、`src/lookup.js`（NOT_FOUND 判定）里，本页按排障与集成的视角统一列出。接口字段的精确定义在[接口参考](/projects/geoip/reference/01-api.html)。

## 核心特性

- **错误结构两级** — 入口层错误（400 无 IP、405 方法）只有 `code` + `error`；数据层 `LookupError` 带 `errorCode` 与 `ip`
- **地址族双向校验** — 显式 IP 与 `type` 不符报 400，访问者连接与 `type` 不符报 404
- **解析器防御性校验** — MMDB 限定 `record_size` 24/28/32、解码量上限 20 万；IPDB 校验长度与元数据一致；xdb 校验 structure/policy/段索引边界
- **下载下限校验** — 数据库更新脚本拒绝小于 1MB 的下载内容，避免把错误页写进库
- **不谎报数据** — 无区划编码来源就不输出编码字段；国家码都缺则留空串而非 `null`
- **函数包体积红线** — 库走 Blobs，绝不打进函数包（zip 50MB / 解压 250MB 上限）

## 使用场景

- **集成错误处理**：按 `errorCode` 分支处理非法 IP、无数据、参数错，见下「错误码全表」
- **地址族校验**：只对 IPv4/IPv6 特定场景启用 `type`，见[查询场景](/projects/geoip/guide/02-query-scenarios.html)
- **定位「查不到」**：理解 NOT_FOUND 判定依据，避免误判为故障
- **排障库解析失败**：用 healthz 与错误信息定位是哪个库、哪类校验没过

## 错误码全表

| HTTP | errorCode | 触发条件 | 返回体要点 |
| --- | --- | --- | --- |
| 400 | `INVALID_IP` | `parseIp()` 无法解析输入 | `LookupError`，带 `ip` |
| 400 | `INVALID_LANG` | `lang` 归一后为 null（如 `fr`） | `{code:400,errorCode,error}` |
| 400 | `INVALID_DB` | `db`/`source` 归一后为 null（如 `foobar`） | 同上 |
| 400 | `INVALID_TYPE` | `type` 非 ip4/ip6（如 `ip9`） | 同上 |
| 400 | `IP_VERSION_MISMATCH` | 显式 IP 族 ≠ `type` 指定族 | `{code:400,errorCode,error}` |
| 400 | 无 | 完全没给 IP（路径、query、连接 IP 都为空） | `{code:400,error:"请提供 IP：..."}` |
| 404 | `NOT_FOUND` | 所选库都没有国家信息 | `LookupError`，带 `ip` |
| 404 | `IP_VERSION_NOT_FOUND` | 查访问者自己时其连接族 ≠ `type` | `{code:404,errorCode,error}` |
| 405 | 无 | 非 GET/HEAD/OPTIONS 方法 | `{code:405,error:"method not allowed"}` |
| 500 | 无 | 非 `LookupError` 的内部错误 | `{code:500,error:err.message}` |
| 503 | 无 | healthz 加载失败 | `{ok:false,error:err.message}` |

### 地址族校验矩阵

`type=ip4|ip6` 对两类输入的行为不同：

| 场景 | type | 结果 |
| --- | --- | --- |
| 显式 IP `223.5.5.5` | `ip4` | 200（族相符） |
| 显式 IP `223.5.5.5` | `ip6` | 400 `IP_VERSION_MISMATCH` |
| 显式 IP `2400:3200::1` | `ip4` | 400 `IP_VERSION_MISMATCH` |
| 查访问者自己（连接 IPv4） | `ip4` | 200 |
| 查访问者自己（连接 IPv4） | `ip6` | 404 `IP_VERSION_NOT_FOUND` |
| 查访问者自己（连接 IPv6） | `ip6` | 200 |
| 任意 | `ip9` | 400 `INVALID_TYPE` |

`::ffff:1.2.3.4` 这类 IPv4-mapped 地址归一为 IPv4（version 4），受 `type=ip4` 约束；`[::1]:8080`、`1.2.3.4:8080` 会被剥掉括号/端口后解析。

## 配置

### 解析器硬性边界

| 解析器 | 校验项 | 上限 / 取值 | 失败行为 |
| --- | --- | --- | --- |
| MMDB（`src/mmdb.js`） | metadata 标记 | 尾部 128KB 内查找 `ab cd ef 4d 61 78...` 标记 | 找不到报「不是合法 MaxMind DB」 |
| MMDB | `record_size` | 仅 24 / 28 / 32 | 其他值报「不支持的 record_size」 |
| MMDB | 解码量 | `MAX_DECODED_VALUES = 200000` | 超限报「指针链放大，已中止本次查询」 |
| MMDB | metadata 段 | 最多 128KB（`METADATA_MAX_SIZE`） | 超限取不到标记 |
| IPDB（`src/ipdb.js`） | 文件长度 | ≥ 4 字节；等于 `4 + metaLen + total_size` | 不一致报「文件长度与元数据不一致」 |
| IPDB | 元数据 | `fields` 非空数组、有 `node_count` / `total_size` | 缺失报「元数据缺少字段声明」 |
| IPDB | 地址族标志 | `ip_version` 的 bit0=IPv4、bit1=IPv6 | 查询地址族不支持返回 null |
| xdb（`src/ip2region.js`） | 文件长度 | ≥ 256 + 65536×8（向量索引区） | 过小报「不是合法 xdb」 |
| xdb | `structure` | 仅 2（IPv4）/ 3（IPv4+IPv6） | 其他值报「不支持的 structure」 |
| xdb | `index policy` | 仅 1（向量索引） | 其他值报「仅支持向量索引」 |
| xdb | 段索引边界 | `first ≥ SEGMENT_START`、`last ≥ first`、步长整除、末段不越界 | 越界报「段索引边界非法」 |
| xdb | 记录指针 | `ptr + size ≤ buffer.length` | 越界报「记录指针越界」 |

### 更新脚本边界

| 项 | 值 | 说明 |
| --- | --- | --- |
| 下载大小下限 | 1MB（`MIN_SIZE`） | 低于此值视为错误页或截断，不覆盖本地库 |
| 下载重试 | 3 次，间隔 `2s × attempt` | API 30s 超时、二进制 180s 超时 |
| 拉取失败处理 | 仅告警、不中断其余源 | 失败源不写库，`failed=<n>` 写入 GITHUB_OUTPUT |
| 写入方式 | 同目录临时文件 + rename | 原子替换、不跨盘、兼容 Windows |

### 函数与部署限制

| 项 | 值 | 说明 |
| --- | --- | --- |
| 函数方法 | GET / HEAD / OPTIONS | 其他返回 405 |
| 函数包 | esbuild 打包，库不入包 | zip 50MB / 解压 250MB 上限；库走 Blobs |
| 函数内存 | 平台默认 1GB | Free 计划不显式配置 |
| Blob 读取 | 不支持 Range，整份取回 | 由 `MemorySource` 提供随机访问 |
| Netlify Free 计费 | 300 credits/月；生产部署 15/次 | 每周更新约 4 次 = 60 credits，留在额度内 |
| 自动更新频率 | 每周一北京时间 00:00 | 每天更新会触发约 30 次部署，超出 Free 额度 |

### 刻意不输出的字段

| 字段 | 原因 |
| --- | --- |
| `geocode` / `provinceCode` / `cityCode` / `districtCode` | 五个库都没有可靠区划编码来源，不返回空值或编造 |
| `countryCode`（无数据时） | 留空串，不返回字符串 `null`；前端显示「—」 |
| `geoCenter`（qqwry/ip2region 模式） | 只有 GeoLite2 City 有坐标，其他库无此维度 |
| `districts`（非 qqwry 命中） | 只有纯真库提供 `district_name` |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 查不到一个「应该存在」的 IP | 用什么 `db`、该库是否含此 IP | NOT_FOUND 依据所选库；`db=qqwry` 查不到不代表 `db=all` 也查不到 |
| healthz 503 且 error 含「metadata」 | 对应库文件是否损坏或不匹配 | 解析器在 open 阶段就校验格式，损坏库会在加载时报错 |
| 更新后部分库没变 | `changed` / `failed` 输出 | sha256 一致则跳过；拉取失败的源不覆盖本地文件 |
| 函数包超限报错 | 是否把 `data/` 加进了 included_files | 库必须走 Blobs，见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html) |

<div class="faq">
  <div class="faq-item">
    <h4>400 和 404 的 errorCode 有什么区别？</h4>
    <p>400 是输入问题（IP/lang/db/type 非法、族不符），404 是「库里没找到」或「访问者连接没有指定族」。入口层的 400（没给 IP）与 405 没有 errorCode，只有 <code>code</code> 和 <code>error</code>。</p>
  </div>
  <div class="faq-item">
    <h4>MMDB 解码量上限是防什么？</h4>
    <p>防止恶意或损坏库里的指针链自我引用导致无限解码。<code>MAX_DECODED_VALUES = 200000</code> 超限即中止本次查询，属防御性设计。</p>
  </div>
  <div class="faq-item">
    <h4>为什么每周更新而不是每天？</h4>
    <p>Netlify Free 每月 300 credits，生产部署 15/次。每天 push 约 30 次 = 450 直接超额并导致站点暂停；每周约 4 次 = 60，可长期留在额度内。</p>
  </div>
</div>

更多错误场景见[接口参考](/projects/geoip/reference/01-api.html)与[故障排查](/projects/geoip/dev/04-troubleshooting.html)。

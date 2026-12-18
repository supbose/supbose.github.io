---
layout: DocLayout
sidebar: false
title: '解析器实现'
tagline: 'MMDB / IPDB / xdb 三种只读解析器的格式、关键实现与防御性校验'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'MaxMind DB / 纯真 ipdb / ip2region xdb / 异步随机访问'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 自己实现了三个只读 IP 库解析器，没有引入第三方解析包：MMDB（MaxMind DB，用于 GeoLite2 City/ASN）、IPDB（纯真 `qqwry.ipdb`）、xdb（ip2region v4/v6）。三者都通过统一的异步字节源 `MemorySource` 随机访问——Netlify Blobs 不支持 Range，库被整份取回后交给 `MemorySource`，解析器用 `await source.read(offset, length)` 读字节。

这种设计有两个收益：一是函数包只含自研代码、体积小；二是解析过程完全可控，能针对损坏数据加防御性校验。本页按格式讲解每个解析器的关键实现，帮助你改代码时知道边界在哪。调用与字段合并见[架构与请求链路](/projects/geoip/dev/01-architecture.html)与[数据源与字段来源](/projects/geoip/reference/03-data-sources.html)。

## 核心特性

- **全异步读取** — 所有字节访问都是 `await source.read(...)`，配合块缓存（`Decoder._read` 缓存 4096 字节窗口）减少 async 次数
- **MMDB 完整类型解码** — 支持 pointer / utf8 / double / bytes / uint16/32/64/128 / map / int32 / array / container / boolean / float 共 15 种类型
- **IPDB 按字段名取值** — `parseRow` 按 `meta.fields` 的名字映射列，避免标准版 8 列与 ipip 付费版 13 列错位
- **xdb 向量索引 + 二分** — 256 字节头 + 65536 桶向量索引，桶内二分查找段
- **IPv4/IPv6 双栈** — MMDB 用 `_ipv4StartNode()` 走 IPv4 子树，xdb structure 3 用 16 字节网络序比较
- **防御性校验** — record_size 限定、解码量上限、文件长度一致性、段索引边界与指针越界检查

## MemorySource：统一字节源

`src/memory-source.js` 把整份 Buffer 包装成解析器接口：

| 方法 | 行为 |
| --- | --- |
| `constructor(id, buffer)` | 存 buffer、`size = buffer.length`、`fetches = 1` |
| `read(offset, length)` | 越界（offset<0 / length<0 / offset+length>size）抛错；否则返回 `buffer.subarray(offset, offset+length)` |
| `readRange(offset, length)` | 转调 `read` |
| `close()` | 空实现（内存无需关闭） |

三个解析器都接受形如 `{id, size, read, readRange}` 的 source，因此同一份库既能用 `MemorySource`（内存）也能换成其他实现（如本地文件的异步源），而解析器不变。

## MMDB 解析器（src/mmdb.js）

**文件布局**：搜索树（tree）+ 16 字节分隔 + 数据段 + metadata（尾部，最多 128KB）。metadata 以固定标记 `ab cd ef 4d 61 78 4d 69 6e 64 2e 63 6f 6d`（"MaxMind.com"）结尾，`findMarker` 从尾部向前找。

**初始化 (`Mmdb.open`)**：

1. 取尾部 `min(size, 128KB)`，找 metadata 标记，找不到报「不是合法 MaxMind DB」
2. 用 `ByteWindow`（带 base 偏移的窗口）在 metadata 段解码，要求 `node_count` 为 number
3. 校验 `record_size ∈ {24,28,32}`，计算 `nodeSize = record_size/4`、`treeSize = nodeCount × nodeSize`、`dataStart = treeSize + 16`
4. 创建 `Decoder(this.src, this.dataStart)`，缓存 `_ipv4Start`

**查询 (`lookup(bytes)`)**：

- IPv6 库查 32 位地址时先走 `_ipv4StartNode()`（前 96 位走 0 分支找到 IPv4 起点）
- IPv4 库查非 32 位地址返回 null
- 按位遍历搜索树：`node = _record(node, bit)`，`node < nodeCount` 时继续，越过则 `pos = treeSize + (node - nodeCount)` 解码数据段

**record_size 三种布局**（`_record`）：

| record_size | nodeSize | 取值 |
| --- | --- | --- |
| 32 | 4 字节 | 按 index 取 4 字节大端 |
| 24 | 3 字节 | index 0 取前三字节，index 1 取后三字节 |
| 28 | 4 字节 | 跨字节拼 28 位（index 0 用高 4 位 + 3 字节，index 1 用低 4 位 + 3 字节） |

**解码器 (`Decoder.decoder`)**：

- `decode(pos)` 读控制字节：高 3 位为类型，低 5 位为大小；类型为 0 时下一字节 +7 得真实类型
- pointer：按 psize(0..3) 拼偏移，递归解码 `dataStart + POINTER_VALUE_OFFSET[psize] + packed`；`POINTER_VALUE_OFFSET = [0,2048,526336,0]`
- size 扩展：29 → +1 字节、30 → 285+2 字节、31 → 65821+3 字节
- 每次 `decode()` 递增 `decoded`，超过 `MAX_DECODED_VALUES = 200000` 抛错（防指针链放大）
- UTF-8 用单例 `TextDecoder`（避免每条记录构造）；uint64 用 BigInt 后转 Number，uint128 输出 `0x` + 32 位十六进制字符串

## IPDB 解析器（src/ipdb.js）

**文件布局**：4 字节大端 meta 长度 + meta JSON + data 区。`meta` 含 `fields`（列名数组）、`node_count`、`total_size`、`ip_version`。

**初始化 (`IpdbReader.open`)**：

1. 文件 < 4 字节报「文件过小」
2. 读 4 字节得 metaLen，校验 `size ≥ 4 + metaLen`
3. 解码 meta JSON，校验 `fields` 为非空数组、有 `node_count` / `total_size`
4. 校验文件长度 == `4 + metaLen + meta.total_size`
5. `pointerBase = 4 + metaLen`，记录 `ipVersion`，计算 IPv4 起始节点 `_findIpv4Start()`（前 96 位走 0 分支）

**查询 (`lookup(ip)`)**：

- `ip_version` 位标志：`IPV4_FLAG=0x01`、`IPV6_FLAG=0x02`；查询地址族不支持返回 null
- IPv4 从 `ipv4Offset` 起、IPv6 从节点 0 起，按位（`bits = bytes.length × 8`）走 `_node(node, bit)`
- `_node` 读 4 字节大端；节点为 0 或越过 `nodeCount` 返回 null
- 命中数据节点后 `_data(node)` 读 2 字节长度 + 内容，`parseRow` 按字段名切成对象

**parseRow 的关键设计**：按 `meta.fields` 的名字填 8 个固定字段（`country_name`/`region_name`/`city_name`/`district_name`/`owner_domain`/`isp_domain`/`country_code`/`continent_code`），列不存在时填空串。这样即使上游换成 ipip 付费版（13 列），只要字段名一致就不会错位。

## xdb 解析器（src/ip2region.js）

**文件布局**（全小端）：

| 偏移 | 内容 |
| --- | --- |
| 0 | u16 structure（2=IPv4，3=IPv4+IPv6） |
| 2 | u16 index policy（仅支持 1=向量索引） |
| 4 | u32 builtAt（秒） |
| 8 | u32 段索引起点 first |
| 12 | u32 段索引末段位置 last |
| 16 | u16 address family（structure 3 时） |
| 256 | 向量索引：65536 桶 × (u32 start, u32 end) |
| first | 段：start / end / u16 size / u32 ptr（size=0 表示该段无数据） |
| ptr | 数据段文本 UTF-8：`国家|省份|城市|ISP|国家码` |

**初始化 (`XdbReader.open`)**：

- 文件 < `SEGMENT_START`（256 + 65536×8）报「不是合法 xdb」
- structure 仅 2/3、policy 仅 1、address family 仅 4/6
- 段索引边界：`first ≥ SEGMENT_START`、`last ≥ first`、`(last-first) % stride === 0`、`last + stride ≤ size`
- `stride = width×2 + 6`（width=4 或 16），`segmentCount = (last-first)/stride + 1`

**查询 (`lookup(ip)`)**：

1. `ip.version !== family` 返回 null
2. 桶号 = `bytes[0]×256 + bytes[1]`，桶位置 = `VECTOR + bucket×8`；`start === 0` 返回 null
3. 地址键：IPv4 用 `u32be(bytes,0)`，IPv6 用 16 字节；`_cmp` 按 family 比较（IPv6 按 4 组 32 位大端逐组比）
4. 桶内二分：`lo..hi = (lastAt-start)/stride`，命中段（`_cmp(at,key) ≤ 0 ≤ _cmp(at+width,key)`）后读 `size` 与 `ptr`
5. `size === 0` 返回 null；`ptr + size > length` 报「记录指针越界」；读文本交 `parseRegion`

**parseRegion**：按 `|` 切分，≥5 列取国家/省/市/ISP/国家码，4 列兼容旧格式（国家码空），不足 4 列返回空记录；`'0'` 与空串归一为空。

## 使用场景

| 场景 | 解析器 | 输入 | 输出 |
| --- | --- | --- | --- |
| 中文行政区与运营商 | IpdbReader | `parseIp` 结果（含 version/bytes） | 按字段名的记录对象 |
| 坐标与英文地名 | Mmdb | `ip.bytes`（4 或 16 字节） | 解码后的 city / asn 对象 |
| 国内/国外补缺 | XdbReader | `parseIp` 结果，按地址族选 v4/v6 库 | `parseRegion` 记录 |
| 库格式损坏排查 | 三者 open 阶段 | 库文件 | 抛出带文件名的具体错误 |

## 配置

解析器没有独立配置项，关键常量写在代码里：

| 常量 | 文件 | 值 | 说明 |
| --- | --- | --- | --- |
| `METADATA_MAX_SIZE` | `src/mmdb.js` | 128KB | metadata 最大读取窗口 |
| `MAX_DECODED_VALUES` | `src/mmdb.js` | 200000 | 单次查询解码上限 |
| `DATA_SECTION_SEPARATOR` | `src/mmdb.js` | 16 | 搜索树与数据段分隔 |
| `HEADER` / `VECTOR` / `SEGMENT_START` | `src/ip2region.js` | 256 / 256 / 256+65536×8 | xdb 固定布局 |
| `IPV4_FLAG` / `IPV6_FLAG` | `src/ipdb.js` | 0x01 / 0x02 | ipdb 地址族标志 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| MMDB open 报「未找到 metadata 标记」 | 文件是否为真 MMDB、是否被截断 | 标记必须在尾部 128KB 内 |
| IPDB open 报「文件长度与元数据不一致」 | 库是否与 meta 匹配 | 期望 `4+metaLen+total_size`，不一致说明文件损坏或版本错配 |
| xdb 报「仅支持向量索引」 | xdb 是否为结构 2/3 且 policy=1 | 其他索引策略不支持，需换库 |
| xdb 查询总返回 null | 地址族是否匹配 | `ip.version` 必须等于 `family`；IPv4-mapped 地址已归一为 v4 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么 MMDB 用 4096 字节块缓存？</h4>
    <p><code>Decoder._read</code> 每次读取时多取最多 4096 字节缓存到 <code>this.win</code>，后续同一窗口内的读取直接 <code>subarray</code>，把大量小 async 读合并成少量大读，降低开销。</p>
  </div>
  <div class="faq-item">
    <h4>IPDB 为什么按字段名而不是列下标取值？</h4>
    <p>纯真标准版 8 列、ipip 付费版 13 列，直接按下标会错位。<code>parseRow</code> 按 <code>meta.fields</code> 的名字映射，字段缺失填空串，兼容不同列数的库。</p>
  </div>
  <div class="faq-item">
    <h4>xdb 的 IPv4 段为什么按小端存？</h4>
    <p>ip2region 格式规定 IPv4 段地址在文件里按小端（数值）存储，查询时用 <code>u32be(ip.bytes,0)</code> 把 IP 字节转成大端数值再与段比较；IPv6 段则按网络序存 16 字节，用 <code>u32be</code> 逐 4 字节比。</p>
  </div>
</div>

更多见[架构与请求链路](/projects/geoip/dev/01-architecture.html)与[测试与基准](/projects/geoip/dev/03-testing-and-bench.html)。

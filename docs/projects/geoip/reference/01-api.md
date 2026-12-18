---
layout: DocLayout
sidebar: false
title: '接口参考'
tagline: 'geoip 全部接口路由、参数、响应结构、字段字典、缓存与 CORS 头'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Functions / Web Fetch API / cz88 对齐响应'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 只有一个 Netlify Function 入口 `netlify/functions/geoip.mjs`，函数路径配置为 `path: ['/api/geoip', '/api/geoip/*']`。所有端点都是它在函数内部按 URL 路径分派的分支：查询端点负责归一化参数、按需加载库、合并查询并返回结果；`healthz` 是诊断端点，报告五库加载状态。本页是接口与响应结构的精确口径，调用示例见[接口上手](/projects/geoip/guide/01-getting-started.html)，字段来源规则见[数据源与字段来源](/projects/geoip/reference/03-data-sources.html)。

响应结构与 cz88 对齐：成功 `code:200` + `data`（camelCase 字段），失败 `code:<httpStatus>` + `errorCode` + `error`。函数用标准 Web `Response`/`Request` API（Netlify Functions 的 V8 运行时），不用 `Response.json()`，而是 `new Response(JSON.stringify(...))` 配 `Content-Type: application/json; charset=utf-8`。所有响应都带 CORS 头 `Access-Control-Allow-Origin: *`。

## 核心特性

- **单一函数四路由** — `/api/geoip`、`/api/geoip/{ip}`、`/api/geoip?ip=`、`/api/geoip/healthz` 全在同一函数内分派
- **GET / HEAD 可用** — `OPTIONS` 返回 204 预检（带 CORS），其他方法返回 405
- **参数归一集中** — `db`/`lang`/`type` 经 `src/lookup.js` 的 `normalizeDb`/`normalizeLang` 与函数内校验，不认识的值报 400
- **逐字段来源标注** — `data.sources` 用 `qqwry`/`ip2region`/`mmdb`/`mmdb-asn`/`fallback` 及 `+map` 后缀标出每个字段的真实来源
- **缓存分级** — 显式 IP 走 CDN 缓存（1 天）+ 浏览器缓存（1 小时），查访问者自己 `private, no-store`，`healthz` `no-store`
- **真实访客 IP 还原** — 经 Cloudflare 代理（带 `cf-ray` 且 host 非 `*.netlify.app`）时用 `cf-connecting-ip`，否则依次取 `x-nf-client-connection-ip`、`x-forwarded-for` 首段、`context.geo.ip`

## 路由总览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET / HEAD | `/api/geoip/{ip}` | 路径形式查询指定 IP，`{ip}` 为第三段（IPv4/IPv6 均可） |
| GET / HEAD | `/api/geoip?ip={ip}` | query 形式查询指定 IP |
| GET / HEAD | `/api/geoip` | 不带 IP，用访问者自己的连接 IP |
| GET / HEAD | `/api/geoip/healthz` | 健康检查：已加载库、节点/段数、加载统计；触发全量加载 |
| OPTIONS | `/api/geoip*` | 预检，返回 204 + CORS |
| 其他 | `/api/geoip*` | 返回 405 `{code:405,error:"method not allowed"}` |

## 请求参数

| 参数 | 类型 / 取值 | 默认值 | 说明 |
| --- | --- | --- | --- |
| 路径段 / `ip` | IPv4 / IPv6 字符串 | 空（查访问者自己） | 两者都给时 `?ip=` 优先于路径段；都不给则查访问者 |
| `db` | `qqwry` / `ip2region` / `mmdb` / `all` | `qqwry`；`lang=en` 且未显式指定时为 `all` | 数据源；别名 `source`；显式指定不被 `lang` 覆盖；非法值 400 `INVALID_DB` |
| `lang` | `zh` / `en` | `zh` | 地名语言；别名归一 `zh-cn`/`cn`→`zh`、`en-us`→`en`；非法值 400 `INVALID_LANG` |
| `type` | `ip4` / `ip6` | 空（不校验） | 地址族校验，归一 `ipv4`→`ip4`、`ipv6`→`ip6`；非法值 400 `INVALID_TYPE` |

**参数处理顺序**（决定错误优先级）：方法检查 → `healthz` 分支 → 确定输入 IP → 解析 `lang`（先于 `db`，因为 `lang=en` 影响 `db` 默认值）→ 解析 `db` → 校验 `type` → 解析地址并与 `type` 比对 → 查询。

`db` 的归一别名（`normalizeDb`）：

| 传入值 | 归一为 |
| --- | --- |
| `qqwry`、`chunzhen`、`default`、空 | `qqwry` |
| `ip2region`、`xdb` | `ip2region` |
| `mmdb`、`city`、`geolite2` | `mmdb` |
| `all`、`auto` | `all` |
| 其他 | `null` → 400 `INVALID_DB` |

## 响应结构

成功：

```json
{
  "code": 200,
  "data": {
    "ip": "223.5.5.5",
    "country": "中国",
    "province": "浙江",
    "city": "杭州",
    "isp": "阿里巴巴anycast公共DNS",
    "iana": "中国",
    "ianaEn": "CN",
    "continent": "AS",
    "countryCode": "CN",
    "db": "qqwry",
    "districts": "",
    "geoCenter": { "latitude": "30.294300", "longitude": "120.166300" },
    "sources": { "country": "qqwry", "countryCode": "qqwry", "province": "qqwry", "city": "qqwry", "isp": "qqwry", "continent": "qqwry", "geoCenter": "mmdb" }
  }
}
```

失败：

```json
{ "code": 404, "errorCode": "NOT_FOUND", "error": "未找到该 IP 的归属地数据: 203.0.113.9", "ip": "203.0.113.9" }
```

`LookupError` 失败会带 `ip` 字段；普通函数内部错误返回 `{"code":500,"error":"..."}`，不带 `errorCode`。

### 字段字典

| 字段 | 类型 | 出现条件 | 含义 |
| --- | --- | --- | --- |
| `ip` | string | 总是 | 归一后的查询地址文本；IPv4-mapped 折叠为点分 IPv4 |
| `country` | string | 总有值（否则 404） | 国家名；`lang=zh` 中文，`lang=en` 优先英文名 |
| `province` | string | 命中时 | 省 / 州 / 行政区名 |
| `city` | string | 命中时 | 城市名 |
| `districts` | string | 仅 qqwry 命中且 `district_name` 非空 | 区县；其他库无此维度，不输出 |
| `isp` | string | 命中时 | 运营商，已按 ISP_MAP 归一（移动→中国移动等）；`lang=en` 可翻英文 |
| `iana` | string | 总有值 | 国家中文名，cz88 风格，与 `country` 同义（英文模式同步翻译后的国家名） |
| `ianaEn` | string | 有国家码时 | 国家码（ISO 3166 alpha2，如 `CN`）；无数据显示空串，不返回字符串 `null` |
| `continent` | string | 命中时 | 大洲：`lang=zh` 为 code（如 `AS`/`EU`），`lang=en` 为名称（如 `Asia`/`Europe`） |
| `countryCode` | string | 有国家码时 | 同 `ianaEn`，cz88 风格字段 |
| `db` | string | 总是 | 本次实际使用的数据源（`qqwry`/`ip2region`/`mmdb`/`all`） |
| `geoCenter` | object | 仅 `db` 含 `mmdb` 且 City 有 location 时 | 经纬度，各 6 位小数字符串 `{latitude,longitude}` |
| `sources` | object | 总是 | 逐字段来源，只列本次实际命中的维度 |

### sources 取值

| 取值 | 含义 |
| --- | --- |
| `qqwry` | 值取自纯真 ipdb |
| `ip2region` | 值取自 ip2region xdb |
| `mmdb` | 值取自 GeoLite2 City |
| `mmdb-asn` | 运营商取自 GeoLite2 ASN 组织名 |
| `fallback` | 兜底来源（预留） |
| `<库>+map` | 值经内置中英映射表翻译，如 `qqwry+map` |

未命中的维度不列入 `sources`；`sources.geoCenter` 固定为 `mmdb`（坐标只来自 City）。

### healthz 响应

```json
{
  "ok": true,
  "load": { "ms": 1234, "bytes": 151000000, "versions": { "city": "etag", "qqwry": "etag" } },
  "dbs": {
    "city": 123456,
    "asn": 123456,
    "qqwry": 123456,
    "ip2region": { "v4": 1000, "v6": 1000 }
  }
}
```

`load.ms` 为累计加载耗时、`load.bytes` 为累计加载字节、`load.versions` 为各库 etag；`dbs` 中 mmdb/ipdb 为 `nodeCount`，ip2region 为 `segmentCount`。库缺失时对应值为 `null`。失败返回 `{ok:false,error:"..."}` 且 503。

## 错误码

| HTTP | errorCode | 触发条件 |
| --- | --- | --- |
| 400 | `INVALID_IP` | IP 地址非法（含空输入之外的解析失败） |
| 400 | `INVALID_LANG` | `lang` 不是 zh/en（含归一别名） |
| 400 | `INVALID_DB` | `db`/`source` 不是四种模式之一 |
| 400 | `INVALID_TYPE` | `type` 不是 ip4/ip6 |
| 400 | `IP_VERSION_MISMATCH` | 显式 IP 的地址族与 `type` 不符 |
| 400 | — | 完全没给 IP：`{"code":400,"error":"请提供 IP：..."}` 无 errorCode |
| 404 | `NOT_FOUND` | 所选数据源都没有国家信息 |
| 404 | `IP_VERSION_NOT_FOUND` | 查访问者自己时，其连接地址族与 `type` 不符 |
| 405 | — | 非 GET/HEAD/OPTIONS 方法 |
| 500 | — | 函数内部错误（非 `LookupError`） |
| 503 | — | healthz 加载失败 |

## 缓存与响应头

| 场景 | 头 | 值 |
| --- | --- | --- |
| 所有响应 | `Content-Type` | `application/json; charset=utf-8` |
| 所有响应 | `Access-Control-Allow-Origin` | `*` |
| 所有响应 | `Access-Control-Allow-Methods` | `GET, HEAD, OPTIONS` |
| 显式 IP 查询 | `netlify-cdn-cache-control` | `public, max-age=86400` |
| 显式 IP 查询 | `Cache-Control` | `public, max-age=3600` |
| 查访问者自己 | `Cache-Control` | `private, no-store`（无 CDN 缓存头） |
| healthz | `Cache-Control` | `no-store` |
| OPTIONS | 仅 CORS 头 | 204 空响应 |

缓存分级的理由：显式 IP 的结果稳定，缓存可省去函数冷启动；访问者 IP 随连接方变化，缓存会串结果。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 浏览器控制台报 CORS | 是否自定义了响应头或走了代理 | 接口统一带 `Access-Control-Allow-Origin: *`，OPTIONS 返回 204 |
| 同一 IP 结果「过期」 | CDN 缓存 1 天 | 显式 IP 命中 CDN 后不再进函数；换库后可用不同查询串或等缓存过期验证 |
| 查自己拿到代理节点地址 | 是否在 CF 后面且 host 是 `*.netlify.app` | 仅当带 `cf-ray` 且 host 非 `*.netlify.app` 才采用 `cf-connecting-ip` |
| 参数大小写不生效 | 是否用了非归一写法 | `lang`/`db`/`type` 均转小写后归一；值名以本页表格为准 |

<div class="faq">
  <div class="faq-item">
    <h4>HEAD 请求会返回响应体吗？</h4>
    <p>函数对 GET 与 HEAD 走同一分支并正常构造 JSON 响应，Netlify 平台会在传输层去掉 HEAD 的响应体；状态码与响应头一致。</p>
  </div>
  <div class="faq-item">
    <h4>errorCode 为空的 400/405 是怎么回事？</h4>
    <p>这两种是函数入口层的校验（没给 IP、方法不支持），早于 <code>LookupError</code>，返回体只有 <code>code</code> 与 <code>error</code>，没有 <code>errorCode</code>；数据层错误才带 <code>errorCode</code>。</p>
  </div>
  <div class="faq-item">
    <h4>为什么国家码有时是空串而不是 "null"？</h4>
    <p>取国家码按 qqwry → ip2region → mmdb 优先取真实值，都缺则留空串；前端查询页把它显示为「—」。项目刻意不返回字符串 <code>"null"</code>。</p>
  </div>
</div>

更多场景见[查询场景](/projects/geoip/guide/02-query-scenarios.html)与[限制与错误](/projects/geoip/reference/04-limits-and-errors.html)。

---
layout: DocLayout
sidebar: false
title: '查询场景'
tagline: '数据源切换、中英地名、地址族校验与字段来源解读的实操示例'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Functions / qqwry / ip2region / GeoLite2'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

接口上手之后，真正要用顺手的是三个正交维度：`db`（用哪个库）、`lang`（地名语言）、`type`（地址族校验）。本页按具体场景给出可复制的命令与期望结果，并解释为什么同一 IP 在不同参数下字段与 `sources` 会变化。三个参数互不冲突，可组合使用；解析与合并逻辑在 `src/lookup.js`，字段来源规则见[数据源与字段来源](/projects/geoip/reference/03-data-sources.html)。

所有这些场景都基于同一个函数入口 `/api/geoip`，把 `<站点>` 换成你的实际域名即可。字段字典与错误码的精确定义在[接口参考](/projects/geoip/reference/01-api.html)与[限制与错误](/projects/geoip/reference/04-limits-and-errors.html)。

## 核心特性

- **`db` 四选一** — `qqwry`（默认，纯真）、`ip2region`（v4/v6 xdb）、`mmdb`（GeoLite2 City/ASN）、`all`（三库按维度合并）
- **`db` 有别名** — `source` 与 `db` 等价；归一逻辑还接受 `default`/`chunzhen`→`qqwry`、`xdb`→`ip2region`、`city`/`geolite2`→`mmdb`、`auto`→`all`
- **`lang` 只影响地名** — `zh`（默认）保持中文；`en` 时国家/省/市/大洲优先取 City 英文名，缺英文用内置映射表翻中文，均未命中保留中文
- **`lang=en` 改变默认库** — 未显式指定 `db` 时默认从 `qqwry` 切到 `all`，以拿到坐标与原生英文名；显式 `db` 一律不被覆盖
- **`type` 校验地址族** — 显式 IP 族不符报 400 `IP_VERSION_MISMATCH`，查访问者自己时连接族不符报 404 `IP_VERSION_NOT_FOUND`
- **字段来源随 `lang` 变** — 中文时行政区取纯真、坐标取 GeoLite2；英文时行政区与坐标都取 GeoLite2（`db=qqwry` 也会补查 City），`districts`/`isp` 仍来自纯真

## 使用场景

### 场景一：默认中文查询（最省冷启动）

```bash
curl -fsS "https://<站点>/api/geoip/223.5.5.5"
```

仅加载 `qqwry`（约 40MB），返回中文国家/省/市/运营商、`db:"qqwry"`，无 `geoCenter`（纯真库不含坐标）。这是下载量最小、最常用的形态。

### 场景二：英文地名与坐标

```bash
curl -fsS "https://<站点>/api/geoip/223.5.5.5?lang=en"
```

`lang=en` 且未指定 `db` → 默认 `all`，同时拿到 mmdb 的坐标与原生英文名、中文运营商的英文译名：

```json
{"code":200,"data":{"ip":"223.5.5.5","country":"China","province":"Zhejiang","city":"Hangzhou",
"isp":"Alibaba Public DNS","iana":"China","ianaEn":"CN","continent":"Asia","countryCode":"CN",
"db":"all","geoCenter":{"latitude":"30.294300","longitude":"120.166300"},
"sources":{"country":"mmdb","countryCode":"qqwry","province":"mmdb","city":"mmdb","isp":"qqwry+map","continent":"mmdb","geoCenter":"mmdb"}}}
```

注意 `sources.isp` 为 `qqwry+map`：运营商取纯真中文名后经内置映射表翻成英文。`+map` 表示值经过翻译。

### 场景三：只用一个库

```bash
# 只用纯真
curl -fsS "https://<站点>/api/geoip/114.114.114.114?db=qqwry"

# 只用 ip2region（无坐标）
curl -fsS "https://<站点>/api/geoip/223.5.5.5?db=ip2region"

# 只用 GeoLite2（有坐标、英文地名）
curl -fsS "https://<站点>/api/geoip/2.125.160.216?db=mmdb"

# alias：source 等价于 db
curl -fsS "https://<站点>/api/geoip/223.5.5.5?source=ip2region"
```

- `db=qqwry` → 国内省市与运营商来自纯真，`data.db` 为 `qqwry`
- `db=ip2region` → 省市取 ip2region 写法，无 `geoCenter`
- `db=mmdb` → 返回 GeoLite2 坐标（6 位小数）与英文地名；`continent` 取 code

`lang=en` 与显式 `db` 组合时，显式值优先：例如 `?lang=en&db=qqwry` 仍是 `db:"qqwry"`，但函数会额外补查一次 City 库专取英文名（`sources.country` 可能为 `mmdb`，因为英文名取自 City），`NOT_FOUND` 判定仍只依据所选 `db`。

### 场景四：地址族校验

```bash
# 查访问者自己，要求 IPv4 —— 连接是 IPv4 时 200
curl -fsS "https://<站点>/api/geoip?type=ip4"

# 查访问者自己，要求 IPv6 —— 连接是 IPv4 时 404 IP_VERSION_NOT_FOUND
curl -fsS "https://<站点>/api/geoip?type=ip6"

# 显式 IPv4 地址却要求 IPv6 —— 400 IP_VERSION_MISMATCH
curl -fsS "https://<站点>/api/geoip/223.5.5.5?type=ip6"

# IPv6 查询（ip2region v6 库）
curl -fsS "https://<站点>/api/geoip/2400:3200::1?db=ip2region"
```

`type` 接受 `ip4`/`ipv4`/`ip6`/`ipv6`（大小写不敏感）；其他值报 400 `INVALID_TYPE`。`::ffff:1.2.3.4` 这类 IPv4-mapped 地址会归一为 IPv4，受 `type=ip4` 约束。

### 场景五：国外地名翻译

```bash
# 8.8.8.8（加州/圣克拉拉/山景城/Google DNS）→ 全英文
curl -fsS "https://<站点>/api/geoip/8.8.8.8?db=all&lang=en"
```

City 库缺省市时，用 `qqwry` 的中文值经内置映射表翻译：加州→`California`、圣克拉拉→`Santa Clara`、山景城→`Mountain View`，运营商 `谷歌公司DNS服务器`→`Google Public DNS`，`sources` 相应标 `+map`。未收录的地名保留中文，不虚构英文名。

## 配置

三个查询参数的可选值与默认值：

| 参数 | 可选值 | 默认值 | 边界 |
| --- | --- | --- | --- |
| `db` / `source` | `qqwry`、`ip2region`、`mmdb`、`all`（含归一别名） | `zh` 时 `qqwry`，`en` 且未指定时 `all` | 非法值 400 `INVALID_DB` |
| `lang` | `zh`（含 `zh-cn`/`cn`）、`en`（含 `en-us`） | `zh` | 非法值 400 `INVALID_LANG` |
| `type` | `ip4`/`ipv4`、`ip6`/`ipv6` | 空（不校验） | 非法值 400 `INVALID_TYPE`；族不符见上 |

`db` 与 `lang` 的组合会改变加载哪些库（按需加载）：

| db | lang | 加载的库 |
| --- | --- | --- |
| `qqwry` | `zh` | 仅 `qqwry` |
| `qqwry` | `en` | `qqwry` + `city`（补查英文名） |
| `ip2region` | `zh` | v4 + v6 xdb |
| `mmdb` | 任意 | city + asn |
| `all` | 任意 | 全部五库 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| `db=qqwry` 却返回 `sources.city=mmdb` | 是否 `lang=en` | 英文模式会补查 City 库取英文名，属预期；`sources` 反映真实取值来源 |
| `db=all` 时行政区与坐标对不上 | 看 `sources` 各字段 | 中文模式下行政区取纯真（注册地）、坐标取 GeoLite2（城市中心点），本就可能不一致 |
| 显式 `db` 没生效 | 是否同时传了 `lang=en` | 显式 `db` 不会被 `lang` 覆盖；若仍异常检查参数名是否为 `db` 或 `source` |
| 英文地名仍是中文 | 该地名是否收录 | 内置映射表未收录时保留中文、不虚构；可核对 `src/zh-en-map.js` |

<div class="faq">
  <div class="faq-item">
    <h4>db=all 是不是「哪个库有就用哪个」按字段随便拼？</h4>
    <p>是按维度有固定优先级的合并：国家码 qqwry → ip2region → mmdb；国家/省/市 qqwry → ip2region → GeoLite2 zh-CN；运营商 qqwry → ip2region → mmdb-asn，再做归一。<code>lang=en</code> 时名称优先取 City 的英文名。<code>sources</code> 会逐字段标出真实来源。</p>
  </div>
  <div class="faq-item">
    <h4>为什么区县（districts）只有纯真模式才有？</h4>
    <p>只有 <code>qqwry.ipdb</code> 提供 <code>district_name</code> 字段，GeoLite2 与 ip2region 的解析结果里没有区县维度；未命中就不输出，避免虚构。</p>
  </div>
  <div class="faq-item">
    <h4>区划编码（geocode / provinceCode 等）能返回吗？</h4>
    <p>不能。五个库都没有可靠的区划编码数据来源，项目选择不输出这些字段，而不是返回空字符串或编造值。</p>
  </div>
</div>

更多场景见[接口参考](/projects/geoip/reference/01-api.html)与[自带查询页](/projects/geoip/guide/03-web-page.html)。

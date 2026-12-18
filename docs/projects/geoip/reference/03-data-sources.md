---
layout: DocLayout
sidebar: false
title: '数据源与字段来源'
tagline: '五库优先级、字段来源由 lang 决定的规则、中英映射表与翻译链'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'qqwry.ipdb / ip2region xdb / GeoLite2 MMDB / zh-en-map'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 用一个函数查询五份 IP 库：`qqwry.ipdb`（纯真，约 40MB）、`ip2region_v4.xdb` / `ip2region_v6.xdb`（街区级 xdb）、`GeoLite2-City.mmdb`（城市坐标与多语言名）、`GeoLite2-ASN.mmdb`（ASN 组织名）。合并逻辑集中在 `src/lookup.js` 的 `GeoLookup`，字段翻译在 `src/zh-en-map.js`。理解本页能解释一个常见困惑：为什么同样的 IP，`db=all` 时行政区与坐标可能来自不同库、甚至对不上。

核心结论：**字段来源由 `lang` 决定，不由 `db` 决定**。`db` 决定「读哪些库」，`lang` 决定「名称取哪套」。中文模式下国家/省/市优先取纯真中文名，坐标取 GeoLite2；英文模式下名称优先取 GeoLite2 City 的 `names.en`，即便 `db=qqwry` 也会补查一次 City 库专取英文名。`sources` 逐字段标注真实来源，是判断可信度的依据。

## 核心特性

- **五库各有分工** — 纯真出中文行政区与运营商、区县；ip2region 补缺国家/省/市；GeoLite2 City 出坐标与英文名；ASN 出组织名
- **优先级固定** — 国家码 qqwry→ip2region→mmdb；行政区 qqwry→ip2region→GeoLite2 zh-CN；运营商 qqwry→ip2region→mmdb-asn
- **`lang=en` 改默认库** — 未显式指定 `db` 时从 `qqwry` 切到 `all`，信息最全
- **补查不影响 NOT_FOUND** — `lang=en&db=qqwry` 会补查 City 取英文名，但「查不到」判定仍只看所选 db
- **中英映射表离线** — 国内地名用拼音、国外用通行英文名、运营商含公共 DNS，全程本地翻译，无外部翻译 API
- **不虚构字段** — 映射表未收录保留中文；无区划编码数据来源则不输出 `geocode` 等字段

## 五库职责

| 库文件 | 格式 | 提供字段 | 解析器 |
| --- | --- | --- | --- |
| `qqwry.ipdb` | 纯真 ipdb（字段按 `meta.fields` 名取值） | 国家/省/市/区县中文名、国家码、大洲码、运营商（`isp_domain`/`owner_domain`） | `src/ipdb.js` |
| `ip2region_v4.xdb` | ip2region xdb（structure 2 / policy 1） | 国家/省/市、ISP、国家码（`国家\|省\|市\|ISP\|国家码`） | `src/ip2region.js` |
| `ip2region_v6.xdb` | ip2region xdb（structure 3，地址族 6） | 同上，IPv6 段 | `src/ip2region.js` |
| `GeoLite2-City.mmdb` | MaxMind DB | 多语言国家/省/市名（`names.en` / `names.zh-CN`）、国家码、大洲、经纬度 | `src/mmdb.js` |
| `GeoLite2-ASN.mmdb` | MaxMind DB | ASN 组织名（`autonomous_system_organization`） | `src/mmdb.js` |

`data/Country-without-asn.mmdb` 仅留档，不上传部署、不参与查询。`data/` 目录约 144MB（五库合计），授权明细见[开源协议与声明](/projects/geoip/license/PROJECT_NOTICE.html)。

## 字段优先级

`db=all` 时各维度按固定优先级取第一个非空值，`first()` 函数同时记录命中来源：

| 字段 | `lang=zh` 优先级 | `lang=en` 优先级 |
| --- | --- | --- |
| `country` | qqwry `country_name` → ip2region `country_name` → City `names.zh-CN` | City `names.en` → 上述中文候选 → City `names.zh-CN`，再对中文值查映射表 |
| `countryCode` / `ianaEn` | qqwry `country_code` → ip2region `country_code` → City `iso_code` | 同左（国家码不受 lang 影响） |
| `province` | qqwry `region_name` → ip2region `province` → City 省 `names.zh-CN` | City 省 `names.en` → 上述中文候选 → City 中文名，再查映射表 |
| `city` | qqwry `city_name` → ip2region `city` → City `names.zh-CN` | City `names.en` → 上述中文候选 → City 中文名，再查映射表 |
| `isp` | qqwry `isp_domain` → ip2region `isp` → ASN 组织名，再归一 | 同左，再对中文运营商查映射表 |
| `continent` | qqwry `continent_code` → City `continent.code` | City `continent.names.en` → qqwry code → City code |
| `districts` | qqwry `district_name`（仅此库有） | 同左，再查国外/城市映射表 |
| `geoCenter` | City `location`（仅 `db` 含 mmdb 时） | 同左（不受 lang 影响） |

`NOT_FOUND` 判定：三个来源（City、qqwry `country_code`、ip2region `country_code`）都没有国家信息才抛 404；`lang=en` 的 City 补查不改变这一判定。

## 中英映射表（zh-en-map.js）

`lang=en` 时，对仍是中文的字段查内置映射表，命中则替换并把 `sources` 标为 `<原库>+map`；未命中保留中文、来源不变。表规模与内容：

| 表 | 规模 | 用途 |
| --- | --- | --- |
| `PROVINCE_EN` | 34 条（含直辖市、港澳台） | 省级行政区；港澳台写作 `Hong Kong, China` / `Macao, China` / `Taiwan, China` |
| `CITY_EN` | 380+ 条 | 地级市及常见自治州/地区，按拼音（四川→Sichuan、成都→Chengdu、西安→Xi'an） |
| `FOREIGN_REGION_EN` | 40 条 | 国外行政区/城市/区县（加利福尼亚州→California、山景城→Mountain View、平壤→Pyongyang） |
| `COUNTRY_EN` | 32 条 | 常见国家名（美国→United States、澳大利亚→Australia） |
| `ISP_EN` | 26 条 | 运营商，按包含匹配、长名在前（谷歌公司DNS服务器→Google Public DNS、OpenDNS、Cloudflare） |

翻译辅助函数：

- `normalizeRegion(raw)`：先去行政后缀（`特别行政区`/`维吾尔自治区`/`自治区`/`自治州`/`地区`/`盟`/`省`/`市`，长的在前），再逐个剥离尾部民族名（如「阿坝藏族羌族自治州」→「阿坝」），循环直到不再变化
- `translateRegion(raw, ...tables)`：已是英文或空则返回空（调用方跳过）；否则按归一后的键依次查多张表，国内表优先、国外表兜底
- `translateIsp(raw)`：按 `ISP_EN` 顺序包含匹配，命中返回英文名
- `hasChinese`：正则 `/[\u3400-\u9fff]/` 判断是否需要翻译

## lang 与 db 的交互

`lang=en` 且未显式指定 `db` 时，函数默认 `db=all`（信息最全），因此一次查询就能拿到 mmdb 的坐标、原生英文名与中文运营商的英文译名。若显式指定 `db`，则尊重显式值，但 `src/lookup.js` 的 `enCity` 分支会在所选 db 不含 mmdb 时补查一次 City 库专取英文名：

| 请求 | 实际 db | 补查 City | 典型 sources |
| --- | --- | --- | --- |
| `?lang=zh` | `qqwry` | 否 | 行政区/运营商 qqwry，无 geoCenter |
| `?lang=en` | `all`（默认） | 否（已在 all 内） | country/province/city mmdb，isp qqwry+map，geoCenter mmdb |
| `?lang=en&db=qqwry` | `qqwry` | 是（专取英文名） | country/province/city 可能为 mmdb，isp qqwry+map，无 geoCenter |
| `?db=mmdb&lang=en` | `mmdb` | 否 | 全字段 mmdb，geoCenter 有值 |

::: tip 行政区与坐标为什么可能不一致
`db=all` + 默认中文时，行政区取自纯真（IP 注册地）、坐标取自 GeoLite2（城市中心点），两者本就可能指向不同地点。`db=all` + 英文时行政区与坐标都来自 GeoLite2，而 `districts` / `isp` 仍来自纯真（经映射表翻译后标 `qqwry+map`）。对一致性敏感的场景请按维度采信 `sources` 或显式指定 `db`。
:::

## 使用场景

| 场景 | 参数 | 效果 |
| --- | --- | --- |
| 最省冷启动的中文查询 | 无（`lang=zh`、`db=qqwry`） | 只载纯真库（约 40MB），中文行政区与运营商 |
| 一次拿全信息 | `lang=en` | 默认 `all`，坐标 + 英文名 + 运营商译名 |
| 只看纯真原始中文 | `db=qqwry&lang=zh` | 行政区/运营商为纯真原文，无 `+map`、无坐标 |
| 国外地名译英文 | `db=all&lang=en` | 加州/圣克拉拉/山景城 → 英文名，Google DNS 译名 |
| 排查字段来源 | 任意 | 读 `sources`，判断可信度与是否经过翻译 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 英文地名仍是中文 | 映射表是否收录该值 | 未收录保留中文、不虚构；可查 `src/zh-en-map.js` 对应表 |
| `sources` 出现 `+map` | 字段是否经过翻译 | `<库>+map` 表示值取自该库后被中英映射表翻译，不是新数据源 |
| `db=qqwry` 却返回 `sources.city=mmdb` | 是否 `lang=en` | 英文模式补查 City 取英文名，属预期 |
| 港澳台英文写法异常 | 检查是否符合官方表述 | 项目统一写 `Hong Kong, China` / `Macao, China` / `Taiwan, China`（含台北、高雄等市名也带 `China`） |

<div class="faq">
  <div class="faq-item">
    <h4>ip2region 的 xdb 数据是什么协议？</h4>
    <p>数据文件未单独声明开源协议；项目实现代码为 Apache-2.0 OR MIT，代码协议不自动覆盖数据文件。官方对高精度场景建议购买商业数据。</p>
  </div>
  <div class="faq-item">
    <h4>纯真库对非中国 IP 也给中文省市吗？</h4>
    <p>会。qqwry 对国外 IP 也给中文地名（如「加利福尼亚州」「圣克拉拉」），因此英文翻译把国内表与国外表分开存放：国内表优先、国外表兜底；`districts` 同样参与翻译。</p>
  </div>
  <div class="faq-item">
    <h4>坐标精度是多少？</h4>
    <p>GeoLite2 City 的 `location.latitude` / `longitude` 经 <code>toFixed(6)</code> 格式化为 6 位小数字符串；只有 City 库有坐标，纯真与 ip2region 都没有。</p>
  </div>
</div>

更多细节见[接口参考](/projects/geoip/reference/01-api.html)与[解析器实现](/projects/geoip/dev/02-parsers.html)。

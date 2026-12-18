---
layout: DocLayout
sidebar: false
title: '接口上手'
tagline: '四种请求方式、环境要求、第一次调用与健康检查验证'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Node.js 20+ / Netlify Functions / Netlify Blobs'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 对外只暴露一个 Netlify Function，函数路径配置为 `['/api/geoip', '/api/geoip/*']`。本页带你完成第一次接口调用：从四种请求方式中选一种，查一个显式 IP，再用 `healthz` 确认库已加载。接口响应结构与 cz88 对齐——成功返回 `{"code":200,"data":{...}}`，失败返回 `{"code":<状态码>,"errorCode":"...","error":"..."}`。

调用方不需要任何凭证或注册：接口跨域开放（`Access-Control-Allow-Origin: *`），是开源非商用演示服务。唯一的前置条件是服务已部署上线，拿到形如 `https://<站点>/api/geoip` 的地址。部署方式见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)或[本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)；本地只想验证代码可读[测试与基准](/projects/geoip/dev/03-testing-and-bench.html)。

## 核心特性

- **单一函数多路由** — `/api/geoip`、`/api/geoip/{ip}`、`/api/geoip?ip=`、`/api/geoip/healthz` 都是同一函数按路径分派，共用实例内已加载的库
- **三种输入形态** — 路径段 `/{ip}`、query `?ip=`，两者都不给则查访问者自己的连接 IP
- **显式 IP 可缓存** — 带 IP 的请求返回 `netlify-cdn-cache-control: public, max-age=86400`，命中 CDN 后不进函数；查访问者自己时 `private, no-store`
- **默认纯真库** — 不指定 `db` 时默认 `qqwry`；`lang=en` 且未显式指定 `db` 时默认 `all`（信息最全）
- **IPv4 / IPv6 通吃** — `ipaddr.js` 归一地址，`::ffff:1.2.3.4` 折叠为 IPv4，`[::1]:8080` 等带括号/端口写法也可解析
- **自检端点** — `healthz` 报告五库加载状态、各自节点/段数与累计加载耗时/字节，诊断用，会触发全量加载

## 使用场景

- **查一个已知 IP**：路径形式 `GET /api/geoip/223.5.5.5` 或 query 形式 `GET /api/geoip?ip=223.5.5.5`
- **查访问者自己的 IP**：`GET /api/geoip`（不带任何 IP），前端查询页首屏即用它
- **拿英文地名**：`GET /api/geoip/223.5.5.5?lang=en`，国家或省市取英文名，详见[查询场景](/projects/geoip/guide/02-query-scenarios.html)
- **确认服务健康**：`GET /api/geoip/healthz`，看五库是否都已加载、节点数是否正常
- **浏览器里直接试**：打开部署站点根路径，用自带的单文件查询页，见[自带查询页](/projects/geoip/guide/03-web-page.html)

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| 已部署的服务 | 一个 Netlify 站点并已上线函数 | 本页的 `<站点>` 需替换为实际域名；部署见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html) |
| 客户端 | 任意能发 HTTP GET 的工具 | `curl`、浏览器、Postman 均可 |
| 库已就绪 | Blobs 中五库可读取 | 首次请求按需加载，冷启动较慢属正常；库不存在时查询返回 404 |

### 第一次调用

```bash
# 查询显式 IP（路径形式）；把 <站点> 换成你的实际域名
curl -fsS "https://<站点>/api/geoip/223.5.5.5"
```

期望响应（`code:200`，字段随库数据可能略有差异）：

```json
{"code":200,"data":{"ip":"223.5.5.5","country":"中国","province":"浙江","city":"杭州",
"isp":"阿里巴巴anycast公共DNS","iana":"中国","ianaEn":"CN","continent":"AS","countryCode":"CN",
"db":"qqwry","sources":{"country":"qqwry","countryCode":"qqwry","province":"qqwry","city":"qqwry","isp":"qqwry","continent":"qqwry"}}}
```

验证要点：`code` 为 `200`、`data.db` 为 `qqwry`（默认）、`countryCode` 为 `CN`、`sources` 标注了各字段来源。

### 另外三种请求方式

```bash
# query 形式
curl -fsS "https://<站点>/api/geoip?ip=1.2.3.4"

# 查访问者自己的 IP（服务端用连接 IP；本地 curl 时即你的出口 IP）
curl -fsS "https://<站点>/api/geoip"

# 健康检查：报告已加载库、节点/段数与加载统计
curl -fsS "https://<站点>/api/geoip/healthz"
```

`healthz` 期望响应：

```json
{"ok":true,"load":{"ms":1234,"bytes":151000000,"versions":{"city":"...","qqwry":"..."}},
"dbs":{"city":>0,"asn":>0,"qqwry":>0,"ip2region":{"v4":>0,"v6":>0}}}
```

::: tip healthz 会加载全部五库
普通查询按需加载（默认中文只载 `qqwry`），但 `healthz` 为诊断端点，保持「探测全库」语义，会触发所有库加载，冷启动可达数秒。它带 `Cache-Control: no-store`，每次都真实执行。
:::

### 从返回值读信息

- `data.country` / `province` / `city`：国家、省、市，默认中文；`lang=en` 时为英文名
- `data.isp`：运营商，已做中文运营商归一（移动/联通/电信/广电/铁通 → 中国移动等）
- `data.countryCode` / `ianaEn`：国家码（ISO 3166 alpha2，如 `CN`）；`iana` 为国家中文名
- `data.continent`：大洲，中文模式为 code（如 `AS`），英文模式为名称（如 `Asia`）
- `data.districts`：区县，仅纯真库命中时出现
- `data.geoCenter`：经纬度，仅本次 `db` 含 `mmdb` 时提供
- `data.sources`：逐字段来源，判断可信度用，详见[数据源与字段来源](/projects/geoip/reference/03-data-sources.html)
- `data.db`：本次实际使用的数据源

## 配置

本页涉及的公共请求参数如下，完整口径见[接口参考](/projects/geoip/reference/01-api.html)与[配置项](/projects/geoip/reference/02-configuration.html)。

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 路径段 / `ip` | 空（查访问者自己） | 要查询的地址，IPv4/IPv6 均可 |
| `db`（别名 `source`） | `qqwry`（`lang=en` 且未指定时为 `all`） | 数据源：`qqwry` / `ip2region` / `mmdb` / `all` |
| `lang` | `zh` | 地名语言：`zh`（中文）/ `en`（英文），非法值报 400 |
| `type` | 空（不校验） | 地址族：`ip4` / `ip6`，显式 IP 不符报 400，访问者连接不符报 404 |

各形态默认入口：

| 形态 | 入口 | 说明 |
| --- | --- | --- |
| 线上函数 | `https://<站点>/api/geoip` | 路径 `/api/geoip*`，由函数内 `config.path` 声明 |
| 本地 CLI 开发 | `http://localhost:8888/api/geoip` | `npm run dev` 起 Netlify CLI 的默认端口 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 第一次请求很慢 | 是否冷启动触发按需加载 | 首次需从 Blobs 下载并解析库，后续同实例为内存查询（亚毫秒级） |
| 查询返回 404 `NOT_FOUND` | 是否 IP 确实无数据、库是否可读取 | 三个来源都没有国家信息才判 404；测试可用 `203.0.113.9`（保留地址） |
| 返回 `code:405` | 请求方法是否是 GET/HEAD | 只接受 GET / HEAD 与 OPTIONS 预检；POST 返回 405 |
| 查自己拿到意外的国家 | 是否在 Cloudflare 代理后面 | 经 CF（带 `cf-ray` 且非 `*.netlify.app`）时用 `cf-connecting-ip` 还原真实访客 IP |

<div class="faq">
  <div class="faq-item">
    <h4>需要鉴权吗？要注册账号吗？</h4>
    <p>不需要。接口跨域开放、无鉴权，是开源非商用演示服务；生产使用请注意数据源的授权边界。</p>
  </div>
  <div class="faq-item">
    <h4>为什么查访问者自己的 IP 时结果不缓存？</h4>
    <p>这类响应的 IP 取决于连接方，缓存会导致不同访客拿到同一条结果，因此带 <code>private, no-store</code>；显式 IP 才走 CDN 缓存。</p>
  </div>
  <div class="faq-item">
    <h4>healthz 报错 503 是什么原因？</h4>
    <p>通常是库未加载或 Blob store 读取失败（无 deploy 上下文也没有站点凭证），响应 <code>{"ok":false,"error":"..."}</code>；排查见[故障排查](/projects/geoip/dev/04-troubleshooting.html)。</p>
  </div>
</div>

更多参数与场景见[接口参考](/projects/geoip/reference/01-api.html)与[查询场景](/projects/geoip/guide/02-query-scenarios.html)。

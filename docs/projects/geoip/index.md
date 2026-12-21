---
layout: DocLayout
sidebar: false
title: 'IP 归属地查询 (geoip)'
tagline: 'Netlify Function 版 IP 归属地查询，五库合并、按需加载、返回省市运营商与坐标'
tags: [Web, Serverless, Node.js]
icon: /icons/geoip.svg
headerIcon: /icons/geoip-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://github.com/supbose/a-geoip-api
download: https://geo.qsw.us.ci/
website: https://geo.qsw.us.ci/
version: v1.0.15
platform: 'Netlify Serverless'
type: Web 应用
stack: 'Node.js 20+ / Netlify Functions / Netlify Blobs'
---

## 项目定位

geoip（仓库名 `geoip-netlify`）是一个跑在 Netlify 上的 IP 归属地查询服务：把五份 IP 数据库放进仓库 `data/`，构建期写入 Netlify Blobs，函数在实例内把用到的库读进内存后直接查询，对外提供 `GET /api/geoip/1.2.3.4` 这类 HTTP 接口，返回国家、省、市、区县、运营商、国家码、大洲与经纬度。它同时发布一个单文件查询页（`public/index.html`），访客打开即可看到自己的 IP 与归属地，也能查任意 IP。

项目解决的核心问题是「不自建数据库服务也能提供低延迟归属地查询」。五个库合计约 144MB，不可能塞进 Lambda 的函数包（Netlify Functions 的 zip 上限 50MB、解压上限 250MB），因此库统一走 Blobs；Netlify Blobs 不支持 Range 读取，只能整份取回，项目便在实例内用 `MemorySource` 提供随机访问，解析一次后常驻内存，同实例后续查询为亚毫秒级。

从 1.0.13 起改为**按需加载**：冷启动只下载本次查询需要的库——默认中文查询仅载 `qqwry`（约 40MB，下载量较全量省约 72%），`db` / `lang` 需要其他库时才增量补齐；`healthz` 是诊断端点，仍会触发五库全量加载以报告节点数与段数。查询响应带 `netlify-cdn-cache-control`，同一显式 IP 命中 CDN 后不再进入函数。

源码仓库在 `https://cnb.cool/supbose/geoip`，同步到公开仓库 `https://github.com/supbose/a-geoip-api` 供 Netlify 云端构建与 GitHub Actions 每周更新数据库使用；查询页内的 GitHub 图标也指向后者。项目是开源非商用演示服务，对外提供免费查询。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界（源码 MIT，数据库另保留上游授权）。每一篇都能单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [geoip 文档中心](/projects/geoip/README.html) |
| 使用指南 | 接口调用、查询场景、自带查询页 | [01 接口上手](/projects/geoip/guide/01-getting-started.html) |
| 参考手册 | 接口、配置、数据源、限制与错误 | [01 接口参考](/projects/geoip/reference/01-api.html) |
| 部署运维 | 云端 Git 构建、本地 CLI 部署、数据库更新、升级回滚 | [01 云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html) |
| 开发维护 | 架构与请求链路、解析器、测试基准、故障排查 | [01 架构与请求链路](/projects/geoip/dev/01-architecture.html) |
| 开源协议 | 源码 MIT 与 `data/` 数据库的上游授权边界 | [开源协议与声明](/projects/geoip/license/PROJECT_NOTICE.html) |

## 整体架构

```text
访客浏览器 / API 调用方
  ├─▶ 自带查询页 public/index.html（单文件，自动中英切换）
  │      └─▶ fetch /api/geoip[/{ip}|?ip=][?lang=&db=&type=]
  └─▶ Netlify Edge / CDN（显式 IP 命中缓存则直接返回，不进函数）
         └─▶ Netlify Function  netlify/functions/geoip.mjs（路径 /api/geoip*）
               ├─ 路由与参数归一：ip / db(source) / lang / type / healthz
               ├─ getLookup() → ensure(key) 按需加载五库（并发去重）
               │     └─ openStore()：deploy store → 站点级 store → 本地目录
               │           └─ MemorySource（整份 Buffer 提供随机访问）
               │                 ├─ Mmdb      → GeoLite2-City / ASN
               │                 ├─ IpdbReader→ qqwry.ipdb
               │                 └─ XdbReader → ip2region v4 / v6
               └─ GeoLookup.lookup()：多库合并 + 中文名映射 → {code:200,data:{...}}
```

数据落点分三层：库文件存于构建产物之外的 Netlify Blob store（deploy-specific store 优先，站点级 store 兜底）；函数实例内存保存已解析的 reader（`readers` 对象 + 复用的 `GeoLookup` 实例）；查询页无后端、无 localStorage 持久化，每次加载按访问地重新判定界面语言。函数用 esbuild 打包，入口 import 的 `src/` 会被内联，函数包里不含库文件。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 云端 Git 构建（推荐）</div>
    <div class="value">仓库接到 Netlify 支持的 Git 后 push 即部署，<code>netlify.toml</code> 的 build command 先 <code>inject-version</code> 再 <code>stage-blobs</code>，把 <code>data/</code> 复制成 deploy-specific Blobs</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 本地 CLI 部署</div>
    <div class="value">先 <code>npm run upload:blobs</code> 把五库传到站点级 store，再 <code>npm run deploy</code>（自动设 <code>GEOIP_SKIP_DEPLOY_STORE=1</code> 跳过 staging）</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 本地开发自检</div>
    <div class="value"><code>npm run dev</code> 起 Netlify CLI，函数用 <code>GEOIP_LOCAL_DIR=data</code> 直读目录；<code>npm run verify</code> 跑全量自检</div>
  </div>
  <div class="info-item">
    <div class="label">库更新</div>
    <div class="value">GitHub Actions 每周一北京时间 00:00 拉取上游，按 sha256 比对，仅变化时覆盖 <code>data/</code> 并 push 触发云端构建</div>
  </div>
</div>

### 首次使用

1. 按[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)或[本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)把服务上线，得到形如 `https://<站点>/api/geoip` 的接口地址
2. 用 `curl -fsS "https://<站点>/api/geoip/223.5.5.5"` 查一个显式 IP，确认返回 `code:200` 且 `data.countryCode` 为 `CN`
3. 访问站点根路径打开查询页，检查「你的 IP」是否识别并显示归属地；查询页会自动按访问地切换中英文界面
4. 用 `curl -fsS "https://<站点>/api/geoip/healthz"` 查看已加载库与节点/段数；该诊断端点会触发五库全量加载，冷启动耗时较长属正常
5. 需要英文地名时加 `?lang=en`，需要指定库时加 `?db=mmdb` 等；参数规则见[接口参考](/projects/geoip/reference/01-api.html)

::: tip 先跑起来，还是直接用顺手？
只想让接口跑起来：读[接口上手](/projects/geoip/guide/01-getting-started.html)；要把查询用顺手、理解字段来源：读[查询场景](/projects/geoip/guide/02-query-scenarios.html)与[数据源与字段来源](/projects/geoip/reference/03-data-sources.html)。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么库不直接打进函数包？</h4>
    <p>五库合计约 144MB，远超 Netlify Functions 的 50MB zip / 250MB 解压上限；<code>netlify.toml</code> 用 esbuild 只打包入口与 import 图（<code>src/</code> 已内联），库统一走 Blobs。不要把它改成 <code>included_files</code> 打包。</p>
  </div>
  <div class="faq-item">
    <h4>查访问者自己的 IP 为什么不会被 CDN 缓存？</h4>
    <p>显式 IP 查询带 <code>netlify-cdn-cache-control: public, max-age=86400</code>；不带 IP 时用访问者连接 IP，响应带 <code>Cache-Control: private, no-store</code>，否则不同访客会拿到同一条缓存结果。</p>
  </div>
  <div class="faq-item">
    <h4>源码 MIT，数据库也是 MIT 吗？</h4>
    <p>不是。MIT 只覆盖项目源代码；<code>data/</code> 下各库保留上游授权（GeoLite2 为 GeoLite EULA、qqwry 为 CC BY-SA 4.0、ip2region 数据未单独声明开源协议），商用或大规模分发前须核对，详见[开源协议与声明](/projects/geoip/license/PROJECT_NOTICE.html)。</p>
  </div>
  <div class="faq-item">
    <h4>字段来源为什么有时和 db 参数不一致？</h4>
    <p>字段来源由 <code>lang</code> 决定而非 <code>db</code>：中文时行政区优先取纯真、坐标取 GeoLite2，英文时国家/省/市优先取 GeoLite2 City 的英文名（<code>db=qqwry</code> 也会补查 City 库）。逐字段以 <code>data.sources</code> 为准。</p>
  </div>
</div>

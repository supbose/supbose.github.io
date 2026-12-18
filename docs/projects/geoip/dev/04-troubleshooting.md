---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '启动与部署、查询与缓存、数据库更新三类问题的现象→检查→处理决策'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Functions / Netlify Blobs / GitHub Actions'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 的故障集中在三个面：函数读不到库（部署/存储问题）、查询结果不符预期（参数/来源/缓存问题）、库更新不生效（workflow/同步问题）。本页按「现象 → 先检查 → 怎么处理」给出可执行命令与判断依据，先定位属于哪一类，再按对应分支处理。彻底的边界与错误码见[限制与错误](/projects/geoip/reference/04-limits-and-errors.html)，部署机制见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)与[本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)。

排查时最好从 `healthz` 入手：它触发全量加载并返回 `ok`、`load`（耗时/字节/etag）、`dbs`（节点/段数），能一次区分「函数起没起来」「库读没读到」「哪个库坏了」。

## 核心特性

- **先 healthz 分层** — 503 = 加载失败；`dbs` 某库 null = 该库缺失或损坏
- **三条存储路线** — 云端 deploy store、本地 CLI 站点级 store、dev/自检目录源，走错路线会读不到库
- **错误结构可判层** — 有 `errorCode` = 数据层；无 `errorCode` 的 400/405 = 入口层
- **CDN 缓存会掩盖换库** — 显式 IP 缓存 1 天，验证换库需换 IP 或加查询串
- **函数名与键名固定** — 库按文件名读，改名或改 store 名都会导致查不到

## 使用场景

- 函数报 503 / 查询全 404 → 走「启动与部署」
- 结果不对、字段来源困惑 → 走「查询与缓存」
- 每周更新没跑、换库没上线 → 走「数据库更新」

## 快速上手

### 第一步：用 healthz 分层

```bash
curl -fsS "https://<站点>/api/geoip/healthz"
```

| healthz 结果 | 说明 | 下一步 |
| --- | --- | --- |
| `ok:true`，`dbs` 各库有数 | 加载正常 | 问题在查询参数或缓存，走「查询与缓存」 |
| `ok:false`，error 含 store/凭证 | 存储层失败 | 走「启动与部署」的存储分支 |
| `ok:false`，error 含 metadata/格式 | 库损坏 | 恢复 `data/` 库文件并重新部署 |
| `dbs` 某库为 null | 该库不存在于 store | 检查库是否上传、`BLOB_STORE`/`DB_PREFIX` 是否一致 |

### 启动与部署类

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| 函数全请求 503 | `openStore()` 是否拿到 store 上下文 | 云端确认 deploy store 已上传；本地 CLI 确认 `upload:blobs` 执行过；dev 设 `GEOIP_LOCAL_DIR` |
| healthz 报「无 deploy 上下文也没有站点凭证」 | 构建是否跑了 stage-blobs、站点是否连接 Git | 按部署路线补构建/上传，见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html) |
| 函数报模块找不到 | `@netlify/blobs` 是否动态 import | 改回静态 import（`src/store.mjs` 顶部），让 esbuild 打包 |
| 构建退出码 1 | `data/` 是否存在、五库是否齐 | 补库或设对 `GEOIP_DATA_DIR` |
| 只用文档改动没触发构建 | ignore 规则是否命中 | 预期行为；要强制构建改 `public/` / `src/` 文件 |
| Netlify 构建报 422 | 是否显式配了 functions.memory | 移除 memory 配置，用默认 1GB |

### 查询与缓存类

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| 查询返回 404 NOT_FOUND | 用的什么 `db`、该库是否含此 IP | 换 `db=all` 试；确认不是保留地址（如 203.0.113.x） |
| 显式 IP 结果「过期」 | CDN 缓存（1 天） | 换不常用 IP、加查询串或等缓存过期；查自己永远 no-store |
| 查自己拿到美国 | 是否在 CF 后面、host 是否 `*.netlify.app` | 仅带 `cf-ray` 且非 netlify.app 才用 `cf-connecting-ip`；检查请求头 |
| `db=qqwry` 却返回 mmdb 来源 | 是否 `lang=en` | 英文模式补查 City 取英文名，属预期，见[数据源与字段来源](/projects/geoip/reference/03-data-sources.html) |
| 英文地名仍是中文 | 映射表是否收录 | 未收录保留中文、不虚构；查 `src/zh-en-map.js` |
| 返回 400 | 哪个参数非法 | 对照[错误码表](/projects/geoip/reference/01-api.html)逐项核 `lang`/`db`/`type`/IP |

### 数据库更新类

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| workflow 不触发 | 仓库公开、Actions 启用、cron 时区 | 北京时间周一 00:00 = UTC 周日 16:00；可手动 Run workflow |
| git push 被拒 | `ACCESS_TOKEN` 是否配置、权限 | classic 勾 `repo`；fine-grained 给目标仓库 `Contents: write` |
| 更新日志有失败源 | `[db-update]` 失败清单 | 单源失败不覆盖本地文件，下次自动重试；网络问题等下一轮 |
| 更新成功但线上没变 | Netlify 是否连 GitHub、是否重跑 upload:blobs | 云端路线靠 push 触发构建；本地路线重跑 `npm run upload:blobs` |
| 站点某月不可用 | Netlify 用量 | 每天更新会超 300 credits；保持每周频率 |

## 配置

排障常用命令速查（均在项目根目录执行）：

```bash
# 健康检查（分层第一命令）
curl -fsS "https://<站点>/api/geoip/healthz"

# 空库验证（保留地址，预期 404）
curl -fsS "https://<站点>/api/geoip/203.0.113.9"

# 本地全量自检
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb npm run verify

# 冷启动基准
GEOIP_LOCAL_DIR=data npm run bench

# 手动更新数据库（匿名拉取）
node scripts/update-databases.mjs
```

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 换了 store 名查不到库 | `BLOB_STORE` 函数与构建脚本是否一致 | 两边不一致会各读各的；改 store 名必须同步 |
| 库放子目录后查不到 | `DB_PREFIX` 是否填对 | 实际键名为 `<prefix>/<文件名>` |
| 回滚后仍读新库 | 本地路线是否重跑 upload:blobs | 站点级 store 跨部署保留，不会随代码回滚 |
| 换库后 healthz 正常但查询旧 | 是否 CDN 缓存、是否新部署实例 | healthz 带 no-store 总读真实；显式 IP 可能命中旧缓存 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么 healthz 是排障第一命令？</h4>
    <p>它触发全量加载并返回 <code>ok</code>、<code>load</code>（耗时/字节/etag）与 <code>dbs</code>（各库节点/段数），能一次区分函数是否起来、库是否读到、哪个库损坏，比逐条查询更高效。</p>
  </div>
  <div class="faq-item">
    <h4>404 一定是故障吗？</h4>
    <p>不一定。查不到是合法结果——三个来源都没有国家信息才返回 404 <code>NOT_FOUND</code>，保留地址（如 203.0.113.x）本就无归属地。自检里专门有「无数据 IP → 404」的正向断言。</p>
  </div>
  <div class="faq-item">
    <h4>本地 dev 查不到库要配 store 吗？</h4>
    <p>不用。设 <code>GEOIP_LOCAL_DIR=data</code> 后函数直读本地目录，<code>openStore()</code> 走 <code>localFileStore</code>，不访问 Blobs；只有云端/CLI 部署才涉及 store。</p>
  </div>
</div>

更多见[限制与错误](/projects/geoip/reference/04-limits-and-errors.html)与[测试与基准](/projects/geoip/dev/03-testing-and-bench.html)。

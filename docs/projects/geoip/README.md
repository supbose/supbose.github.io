---
layout: DocLayout
sidebar: false
title: 'geoip 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 是跑在 Netlify 上的 IP 归属地查询服务：仓库 `data/` 放五份 IP 库（约 144MB），构建期写入 Netlify Blobs，函数在实例内按需把库读进内存直接查询，对外提供 `GET /api/geoip/{ip}` 系列接口，并发布一个单文件查询页 `public/index.html`。默认中文查询只加载纯真库（约 40MB），`db` / `lang` 需要其他库时才增量补齐。

本页是全部文档的索引，按「使用指南 / 参考手册 / 部署运维 / 开发维护」四类组织，共 15 篇专题，另加开源协议声明页。每篇都能单独阅读，跨篇引用使用站内链接。

- 当前版本：`1.0.15`（真源为 `package.json` 顶层 `version`，站点登记为 `v1.0.15`）
- 运行时要求：Node.js（`@netlify/blobs@11.1.13` 要求 `>=22.12.0`，`package.json` 声明 `>=20`）；部署在 Netlify Functions（esbuild 打包）
- 接口前缀：`/api/geoip`；健康检查 `/api/geoip/healthz`；默认数据源 `qqwry`

## 文档分类

### 使用指南

面向接口调用者与查询页使用者，从第一次调用到把查询用顺手。

| 文档 | 内容 |
| --- | --- |
| [01 接口上手](/projects/geoip/guide/01-getting-started.html) | 四种请求方式、环境要求、第一次调用与健康检查验证、参数速览 |
| [02 查询场景](/projects/geoip/guide/02-query-scenarios.html) | 指定 IP / 访问者 IP、数据源切换、中英地名、地址族校验、字段解读 |
| [03 自带查询页](/projects/geoip/guide/03-web-page.html) | 单文件查询页的界面、自动语言判定、中英切换、真实请求与响应面板 |

### 参考手册

面向二次开发与排障，给接口、配置、数据源与错误边界的精确口径。

| 文档 | 内容 |
| --- | --- |
| [01 接口参考](/projects/geoip/reference/01-api.html) | 路由、参数全表、响应结构、字段字典、`sources` 取值、缓存与 CORS 头 |
| [02 配置项](/projects/geoip/reference/02-configuration.html) | 环境变量全表、`netlify.toml` 各段、函数路径配置、工具脚本参数 |
| [03 数据源与字段来源](/projects/geoip/reference/03-data-sources.html) | 五库优先级、字段来源由 `lang` 决定的规则、中英映射表与翻译链 |
| [04 限制与错误](/projects/geoip/reference/04-limits-and-errors.html) | 错误码全表、地址族校验、库大小与解码上限、已知限制与边界 |

### 部署运维

从云端构建到本地部署，再到每周换库、升级与回滚。

| 文档 | 内容 |
| --- | --- |
| [01 云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html) | `netlify.toml` 构建命令、deploy store、ignore 规则、首次接入 |
| [02 本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html) | 登录与 link、站点级 store 上传、`GEOIP_SKIP_DEPLOY_STORE` 的作用 |
| [03 每周自动更新数据库](/projects/geoip/deploy/03-database-update.html) | GitHub Actions 定时、sha256 幂等、`ACCESS_TOKEN` 与 Netlify 计费 |
| [04 换库、版本与回滚](/projects/geoip/deploy/04-upgrade-rollback.html) | 覆盖库换源、版本注入、升级验证、回滚与发布门禁 |

### 开发维护

架构、解析器实现、测试基准与故障排查。

| 文档 | 内容 |
| --- | --- |
| [01 架构与请求链路](/projects/geoip/dev/01-architecture.html) | 目录职责、模块调用关系、按需加载链路、请求处理时序 |
| [02 解析器实现](/projects/geoip/dev/02-parsers.html) | MMDB / IPDB / xdb 三种只读解析器的格式与关键实现 |
| [03 测试与基准](/projects/geoip/dev/03-testing-and-bench.html) | `test/verify.js` 全量自检、`bench/load.js` 冷启动基准 |
| [04 故障排查](/projects/geoip/dev/04-troubleshooting.html) | 启动与部署、查询与缓存、数据库更新三类问题的排查决策 |

### 开源协议

许可协议、版权归属与使用边界；源码 MIT，数据库另保留上游授权。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/geoip/license/PROJECT_NOTICE.html) | 源码 MIT、版权归属、`data/` 各库上游授权与使用分发边界 |

## 推荐阅读路径

- **第一次调用**：[接口上手](/projects/geoip/guide/01-getting-started.html) → [接口参考](/projects/geoip/reference/01-api.html) → [限制与错误](/projects/geoip/reference/04-limits-and-errors.html)
- **理解字段**：[查询场景](/projects/geoip/guide/02-query-scenarios.html) → [数据源与字段来源](/projects/geoip/reference/03-data-sources.html)
- **部署上线**：[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)（或 [本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)）→ [每周自动更新数据库](/projects/geoip/deploy/03-database-update.html)
- **换库与升级**：[换库、版本与回滚](/projects/geoip/deploy/04-upgrade-rollback.html) → [测试与基准](/projects/geoip/dev/03-testing-and-bench.html)
- **改代码**：[架构与请求链路](/projects/geoip/dev/01-architecture.html) → [解析器实现](/projects/geoip/dev/02-parsers.html) → [故障排查](/projects/geoip/dev/04-troubleshooting.html)

## 文档约定

- 示例命令默认在**项目根目录**（仓库 `geoip/`）执行；`curl` 示例中的 `<站点>` 指实际部署域名，需自行替换。
- 源码路径统一写成相对仓库根目录的形式（`netlify/functions/geoip.mjs`、`src/lookup.js`、`scripts/stage-blobs.mjs`），便于直接定位。
- 接口路径统一以 `/api/geoip` 为前缀；`healthz` 是同一函数里的诊断分支，不是独立函数。
- 环境变量沿用源码原名（`BLOB_STORE`、`DB_PREFIX`、`GEOIP_DATA_DIR`、`GEOIP_LOCAL_DIR` 等），完整清单见[配置项](/projects/geoip/reference/02-configuration.html)。
- 站内链接一律写真实 `.html` 路径（本站 VitePress 关闭 cleanUrls）；版本号真源是 `package.json` 顶层 `version`。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是 <code>1.0.15</code> 的实现，接口与参数对应 <code>netlify/functions/geoip.mjs</code>，合并逻辑对应 <code>src/lookup.js</code>，配置与构建对应 <code>netlify.toml</code> 和 <code>scripts/</code>；发现偏差优先核对源码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要强调 <code>.html</code> 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/geoip/guide/01-getting-started.html</code> 这种形式，否则会 404。</p>
  </div>
  <div class="faq-item">
    <h4>这是一套多个函数吗？</h4>
    <p>不是。项目只有一个 Netlify Function 入口 <code>geoip.mjs</code>，<code>/api/geoip</code>、<code>/api/geoip/{ip}</code> 与 <code>/api/geoip/healthz</code> 都是它在函数内部按路径分派的分支，共用同一份已加载的库与 <code>GeoLookup</code> 实例。</p>
  </div>
</div>
